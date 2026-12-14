package fps

import (
	"math"
	"math/rand"
	"testing"
)

// simulate alimenta o medidor com 60 s de jogo; rate devolve o FPS de cada frame.
func simulate(rate func() float64) *Estimate {
	var m Meter
	t := 100.0
	for frame := int32(1); t < 160; frame++ {
		t += 1 / rate()
		ticks := t * 64
		m.Add(frame, int32(ticks), float32(ticks-math.Floor(ticks)))
	}
	return m.Result()
}

func TestCapped(t *testing.T) {
	r := rand.New(rand.NewSource(1))
	e := simulate(func() float64 {
		if r.Float64() < 0.2 {
			return 300
		}
		return 400
	})
	// quedas espalhadas em todas as janelas: a media nunca chega a 400, melhor nao chutar limite
	if e.Cap != 0 {
		t.Fatalf("limite falso: %+v", e)
	}
	// quedas em trechos (smoke, multidao): o teto de 400 continua visivel
	i := 0
	e = simulate(func() float64 {
		if i++; i%2000 > 1400 {
			return 320
		}
		return 400
	})
	if e.Cap != 400 {
		t.Fatalf("limite de 400 com quedas: %+v", e)
	}
	e = simulate(func() float64 { return 400 })
	if e.Median < 398 || e.Median > 402 || e.Cap != 400 {
		t.Fatalf("limite de 400: %+v", e)
	}
}

func TestUncapped(t *testing.T) {
	r := rand.New(rand.NewSource(2))
	level, i := 500.0, 0
	e := simulate(func() float64 {
		if i++; i%200 == 0 {
			level = 350 + r.Float64()*250
		}
		return level
	})
	if e.Cap != 0 {
		t.Fatalf("nao devia achar limite: %+v", e)
	}
}

func TestTooShort(t *testing.T) {
	var m Meter
	m.Add(1, 64, 0)
	if m.Result() != nil {
		t.Fatal("esperava nil")
	}
}
