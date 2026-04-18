# Psychophysical Analysis System - Frontend

Next.js 16 frontend for the psychophysical analysis dashboard.

## Setup

1. **Install dependencies:**
   ```bash
   npm install
   ```

2. **Start development server:**
   ```bash
   npm run dev
   ```
   
   Frontend will run on http://localhost:3000

3. **Make sure backend is running:**
   The frontend expects the backend API at `http://localhost:8000`

## Features

- **Video Recording**: Record 2-minute sessions directly in the browser using MediaRecorder API
- **Real-time Analysis**: Upload recordings and track analysis progress with polling
- **Calendar Heatmap**: Visualize daily scores over the last 60 days
- **Trend Charts**: View sub-score trends (fatigue, stress, cognitive load, apathy)
- **Detailed Drill-down**: Click any day to see complete breakdown with raw features

## Project Structure

```
frontend/src/
├── app/
│   ├── page.js              # Main dashboard page
│   ├── layout.js            # Root layout with metadata
│   └── globals.css          # Global styles (TailwindCSS)
├── components/
│   ├── Recorder.jsx         # Video recording component
│   ├── JobStatus.jsx        # Analysis status with polling
│   ├── Heatmap.jsx          # Calendar heatmap visualization
│   ├── TrendChart.jsx       # Line chart for sub-scores
│   └── DayDetail.jsx        # Side panel with detailed breakdown
└── lib/
    └── api.js               # API client for backend communication
```

## Components

### Recorder.jsx
- Uses `navigator.mediaDevices.getUserMedia()` for camera/mic access
- MediaRecorder API for video capture
- 2:00 countdown timer with auto-stop
- Manual stop available after 10 seconds
- Video preview before upload

### JobStatus.jsx
- Polls `/api/status/{job_id}` every 2 seconds
- Rotating status messages for better UX
- Shows completion/error states
- Triggers timeline refresh on completion

### Heatmap.jsx
- Uses `react-calendar-heatmap` library
- Color scale: red (<50) → yellow (50-70) → green (>70)
- Click handler for day selection
- Pulse animation for newly added days

### TrendChart.jsx
- Uses Recharts `LineChart` component
- 4 lines: fatigue, stress, cognitive load, apathy
- Toggle line visibility via legend
- Responsive design

### DayDetail.jsx
- Slide-in panel from right
- Large daily score display
- Sub-scores as progress bars
- Raw features organized by modality (Video/Audio/Text)

## API Integration

All API calls go through `src/lib/api.js`:

- `uploadVideo(file)` - POST to `/api/analyze`
- `getJobStatus(jobId)` - GET from `/api/status/{job_id}`
- `getTimeline()` - GET from `/api/timeline`
- `getDayDetail(date)` - GET from `/api/day/{date}`

## Environment Variables

Create `.env.local` to override API URL:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Browser Compatibility

- **MediaRecorder API**: Chrome 47+, Firefox 25+, Safari 14.1+
- **getUserMedia**: Modern browsers with HTTPS or localhost
- **WebM format**: Supported in Chrome, Firefox, Edge

## Development Notes

- Uses Next.js 16 App Router (not Pages Router)
- TailwindCSS v4 for styling
- Dark mode support via `prefers-color-scheme`
- No TypeScript (uses JavaScript as per project setup)
- Client-side rendering for interactive components (`'use client'`)

## Building for Production

```bash
npm run build
npm start
```

## Troubleshooting

**Camera/microphone not working:**
- Ensure HTTPS or localhost
- Check browser permissions
- Try different browser

**API connection failed:**
- Verify backend is running on port 8000
- Check CORS settings in backend
- Verify `NEXT_PUBLIC_API_URL` if using custom URL

**Heatmap not showing data:**
- Run `python -m app.seed` in backend to generate demo data
- Check browser console for API errors
- Verify backend `/api/timeline` returns data
