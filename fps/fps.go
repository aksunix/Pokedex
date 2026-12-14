// Pacote fps estima o FPS de um jogador a partir dos comandos (usercmd) gravados na demo.
// Cada entrada do input history traz o numero do frame do cliente e o instante (tick + fracao);
// frames avancados dividido pelo tempo passado da o FPS. E uma estimativa, nao o valor real do jogo.
package fps

import (
	"math"
	"sort"
)

const (
	tickRate   = 64.0
	window     = 0.25 // segundos por amostra: dilui o ruido do horario de cada frame
	maxGap     = 0.1  // buraco maior que isso (morte, pausa) nao entra na conta
	minSamples = 40   // cerca de 10 s de jogo
)

type Estimate struct {
	Median  int `json:"median"`
	P10     int `json:"p10"`
	P90     int `json:"p90"`
	Cap     int `json:"cap"` // 0 = nenhum limite aparente
	Samples int `json:"samples"`
}

// Meter acumula as entradas de um jogador, na ordem em que aparecem.
type Meter struct {
	lastFrame int32
	lastTime  float64
	started   bool
	frames    float64
	seconds   float64
	samples   []float64
}

// Add recebe uma entrada: frame do cliente, tick e fracao do tick.
func (m *Meter) Add(frame, tick int32, fraction float32) {
	if frame <= 0 || tick <= 0 {
		return
	}
	t := (float64(tick) + float64(fraction)) / tickRate
	df, dt := float64(frame)-float64(m.lastFrame), t-m.lastTime
	// entrada repetida ou mais antiga (o historico se sobrepoe entre comandos)
	if m.started && df <= 0 && df > -256 {
		return
	}
	ok := m.started && df > 0 && dt > 0 && dt <= maxGap
	m.lastFrame, m.lastTime, m.started = frame, t, true
	if !ok {
		return
	}
	m.frames += df
	m.seconds += dt
	if m.seconds >= window {
		if v := m.frames / m.seconds; v >= 30 && v <= 2000 {
			m.samples = append(m.samples, v)
		}
		m.frames, m.seconds = 0, 0
	}
}

// Result devolve nil quando ha poucas amostras.
func (m *Meter) Result() *Estimate {
	n := len(m.samples)
	if n < minSamples {
		return nil
	}
	s := append([]float64(nil), m.samples...)
	sort.Float64s(s)
	at := func(q float64) float64 { return s[int(q*float64(n-1))] }
	e := &Estimate{
		Median:  int(math.Round(at(0.5))),
		P10:     int(math.Round(at(0.1))),
		P90:     int(math.Round(at(0.9))),
		Samples: n,
	}
	// limite: o quarto de cima das amostras fica colado num teto e quase nada passa dele
	top := at(0.98)
	near, above := 0, 0
	for _, v := range s {
		if v > top*1.02 {
			above++
		} else if v >= top*0.98 {
			near++
		}
	}
	if at(0.75) >= top*0.99 && float64(near) >= 0.25*float64(n) && float64(above) <= 0.01*float64(n) {
		e.Cap = int(math.Round(top/5) * 5)
	}
	return e
}
