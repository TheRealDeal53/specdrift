// Command specdrift-worker runs documentation examples from the Kafka check queue.
//
// It does what the Python worker's execution stage does, without loading the engine: take a
// self-contained job (example code, interpreter paths for both releases, repeats, timeout),
// run the sandbox harness in a fresh work dir per execution with a scrubbed environment and a
// wall-clock timeout that kills the process group, then publish the raw results. Verdicts are
// computed by the Python classifier stage, which reads the executions topic.
//
// Delivery is at-least-once with idempotent consumption: offsets are committed only after the
// results are published, and a job already marked done in Redis (SET NX) is skipped.
package main

import (
	"context"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"log"
	"os"
	"os/exec"
	"os/signal"
	"path/filepath"
	"runtime"
	"syscall"
	"time"

	"github.com/redis/go-redis/v9"
	"github.com/segmentio/kafka-go"
)

type Job struct {
	Job      string            `json:"job"`
	Example  string            `json:"example"`
	Code     string            `json:"code"`
	Python   map[string]string `json:"python"` // side -> interpreter
	Repeats  int               `json:"repeats"`
	TimeoutS float64           `json:"timeout_s"`
	Enqueued float64           `json:"enqueued"`
}

type Exec struct {
	Job    string          `json:"job"`
	Side   string          `json:"side"`
	Repeat int             `json:"repeat"`
	Status string          `json:"status"`
	WallS  float64         `json:"wall_s"`
	Stdout string          `json:"stdout"`
	Result json.RawMessage `json:"result,omitempty"`
	Worker   string  `json:"worker"`
	Enqueued float64 `json:"enqueued"`
	Started  float64 `json:"started"`
}

func runOnce(harness, python, code string, timeout time.Duration) (Exec, error) {
	work, err := os.MkdirTemp("", "specdrift-go-")
	if err != nil {
		return Exec{}, err
	}
	defer os.RemoveAll(work)
	h, err := os.ReadFile(harness)
	if err != nil {
		return Exec{}, err
	}
	if err := os.WriteFile(filepath.Join(work, "_sd_harness.py"), h, 0o600); err != nil {
		return Exec{}, err
	}
	if err := os.WriteFile(filepath.Join(work, "example.py"), []byte(code), 0o600); err != nil {
		return Exec{}, err
	}
	cmd := exec.Command(python, "-I", "_sd_harness.py", "example.py", "result.json")
	cmd.Dir = work
	cmd.Env = []string{"PATH=/usr/bin:/bin", "HOME=" + work, "TMPDIR=" + work, "PYTHONHASHSEED=0",
		"PYTHONDONTWRITEBYTECODE=1", "PYTHONNOUSERSITE=1", "LANG=C.UTF-8", "MPLBACKEND=Agg"}
	cmd.SysProcAttr = &syscall.SysProcAttr{Setpgid: true}
	var out limitedBuffer
	cmd.Stdout = &out
	start := time.Now()
	if err := cmd.Start(); err != nil {
		return Exec{}, err
	}
	done := make(chan error, 1)
	go func() { done <- cmd.Wait() }()
	status := ""
	select {
	case <-done:
	case <-time.After(timeout):
		_ = syscall.Kill(-cmd.Process.Pid, syscall.SIGKILL)
		<-done
		status = "timeout"
	}
	e := Exec{WallS: time.Since(start).Seconds(), Stdout: out.String()}
	if status == "timeout" {
		e.Status = "timeout"
		return e, nil
	}
	res, err := os.ReadFile(filepath.Join(work, "result.json"))
	if err != nil {
		e.Status = "error" // harness died before writing a result (signal, rlimit, os._exit)
		return e, nil
	}
	var head struct {
		Status string `json:"status"`
	}
	_ = json.Unmarshal(res, &head)
	e.Status, e.Result = head.Status, res
	return e, nil
}

type limitedBuffer struct{ b []byte }

func (l *limitedBuffer) Write(p []byte) (int, error) {
	if room := 200_000 - len(l.b); room > 0 {
		if len(p) > room {
			l.b = append(l.b, p[:room]...)
		} else {
			l.b = append(l.b, p...)
		}
	}
	return len(p), nil
}
func (l *limitedBuffer) String() string { return string(l.b) }

func main() {
	broker := flag.String("broker", "127.0.0.1:59092", "Kafka bootstrap server")
	redisURL := flag.String("redis", "redis://localhost:56379/2", "Redis URL for done-markers")
	harness := flag.String("harness", "", "path to specdrift/_target/harness.py")
	host, _ := os.Hostname()
	id := flag.String("id", fmt.Sprintf("go-%s-%d", host, os.Getpid()), "worker id")
	pyOld := flag.String("python-old", "", "override the job's old-release interpreter (e.g. inside a container)")
	pyNew := flag.String("python-new", "", "override the job's new-release interpreter")
	idle := flag.Duration("idle-exit", 20*time.Second, "exit after this long with no messages (0 = never)")
	flag.Parse()
	if *harness == "" {
		log.Fatal("-harness is required")
	}
	ctx, cancel := signal.NotifyContext(context.Background(), syscall.SIGTERM, os.Interrupt)
	defer cancel()
	opt, err := redis.ParseURL(*redisURL)
	if err != nil {
		log.Fatal(err)
	}
	rdb := redis.NewClient(opt)
	reader := kafka.NewReader(kafka.ReaderConfig{Brokers: []string{*broker}, GroupID: "specdrift-go-workers",
		Topic: "specdrift.jobs", MinBytes: 1, MaxBytes: 10e6, StartOffset: kafka.FirstOffset})
	defer reader.Close()
	writer := &kafka.Writer{Addr: kafka.TCP(*broker), Topic: "specdrift.executions", RequiredAcks: kafka.RequireAll,
		Balancer: &kafka.Hash{}, BatchTimeout: 5 * time.Millisecond}
	defer writer.Close()

	processed, dup := 0, 0
	var waits []float64
	for {
		fctx, fcancel := ctx, context.CancelFunc(func() {})
		if *idle > 0 {
			fctx, fcancel = context.WithTimeout(ctx, *idle)
		}
		m, err := reader.FetchMessage(fctx)
		fcancel()
		if err != nil {
			if errors.Is(err, context.DeadlineExceeded) || ctx.Err() != nil {
				break
			}
			log.Printf("fetch: %v", err)
			continue
		}
		var job Job
		if err := json.Unmarshal(m.Value, &job); err != nil {
			log.Printf("bad job: %v", err)
			_ = reader.CommitMessages(ctx, m)
			continue
		}
		if *pyOld != "" {
			job.Python["old"] = *pyOld
		}
		if *pyNew != "" {
			job.Python["new"] = *pyNew
		}
		doneKey := "specdrift:done:" + job.Job
		if n, _ := rdb.Exists(ctx, doneKey).Result(); n > 0 {
			dup++
			_ = reader.CommitMessages(ctx, m)
			continue
		}
		started := float64(time.Now().UnixNano()) / 1e9
		waits = append(waits, started-job.Enqueued)
		var msgs []kafka.Message
		for _, side := range []string{"old", "new"} {
			for i := 0; i < job.Repeats; i++ {
				e, err := runOnce(*harness, job.Python[side], job.Code, time.Duration(job.TimeoutS*float64(time.Second)))
				if err != nil {
					log.Printf("%s %s: %v", job.Example, side, err)
					e.Status = "harness_error"
				}
				e.Job, e.Side, e.Repeat = job.Job, side, i
				e.Worker, e.Enqueued, e.Started = *id, job.Enqueued, started
				b, _ := json.Marshal(e)
				msgs = append(msgs, kafka.Message{Key: []byte(job.Job), Value: b})
			}
		}
		if err := writer.WriteMessages(ctx, msgs...); err != nil {
			log.Printf("publish %s: %v (not committing; will be redelivered)", job.Job, err)
			continue
		}
		if ok, _ := rdb.SetNX(ctx, doneKey, *id, 24*time.Hour).Result(); ok {
			processed++
		} else {
			dup++
		}
		_ = reader.CommitMessages(ctx, m)
	}
	var ms runtime.MemStats
	runtime.ReadMemStats(&ms)
	p95 := 0.0
	if len(waits) > 0 {
		sorted := append([]float64(nil), waits...)
		for i := range sorted {
			for j := i + 1; j < len(sorted); j++ {
				if sorted[j] < sorted[i] {
					sorted[i], sorted[j] = sorted[j], sorted[i]
				}
			}
		}
		p95 = sorted[int(0.95*float64(len(sorted)-1))]
	}
	out, _ := json.Marshal(map[string]any{"worker": *id, "processed": processed, "duplicates_skipped": dup,
		"queue_wait_p95_s": p95, "go_heap_mb": float64(ms.HeapSys) / 1e6})
	fmt.Println(string(out))
}
