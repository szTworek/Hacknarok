# Frontend — Psychophysical State Analysis Dashboard

Next.js 16 + React 19 + TailwindCSS v4 (czysty JavaScript, App Router).

## Setup

```bash
cd frontend
npm install
```

## Run

**Najpierw uruchom backend** (patrz [../backend/README.md](../backend/README.md)) na porcie 8000.

```bash
npm run dev
```

Dashboard: `http://localhost:3000`.

Jeśli backend działa na innym hoście, ustaw w `.env.local`:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Komponenty

- `src/components/Recorder.jsx` — MediaRecorder + timer 2:00 + upload.
- `src/components/JobStatus.jsx` — polling `/api/status/{job_id}` co 2s.
- `src/components/Heatmap.jsx` — `react-calendar-heatmap`, 60 dni, drill-down onClick.
- `src/components/TrendChart.jsx` — Recharts line chart (4 sub-score w czasie).
- `src/components/TodaySummary.jsx` — inline pełne podsumowanie dzisiejszej analizy.
- `src/components/TodayAnalysisCta.jsx` — karta CTA gdy dzisiejsza analiza nie została jeszcze wykonana.
- `src/components/scoreDisplay.jsx` — współdzielone helpery (ProgressBar, Field, RecordDetails).

## Known Mocks

Frontend NIE ma mocków. Mocki są po stronie backendu — zobacz [backend/README.md](../backend/README.md#known-mocks). Frontend konsumuje prawdziwe API — gdy backend dostanie prawdziwe modele, frontend nie wymaga zmian.

## Struktura

```
src/
├── app/
│   ├── layout.js
│   ├── page.js                 dashboard (heatmap + chart + today summary/CTA)
│   ├── analyze/page.js         dedykowana strona nagrywania + analizy
│   ├── summary/[date]/page.js  dedykowana strona podsumowania dla daty
│   ├── api-client.js           fetch wrappery na backend
│   └── globals.css             dark theme + heatmap overrides
├── components/
│   ├── Recorder.jsx
│   ├── JobStatus.jsx
│   ├── Heatmap.jsx
│   ├── TrendChart.jsx
│   ├── TodaySummary.jsx
│   ├── TodayAnalysisCta.jsx
│   └── scoreDisplay.jsx
└── lib/
    └── types.js                JSDoc typedefs (mirror Pydantic)
```
