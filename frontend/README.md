# Image Auto-Labelling Frontend

A modern, user-friendly web interface for the Image Auto-Labelling API. Built with Nuxt 3, TailwindCSS, and shadcn-vue.

## Tech Stack

- **Framework**: Nuxt 3 (Vue 3 + TypeScript)
- **Styling**: TailwindCSS
- **UI Components**: shadcn-vue (Radix Vue + CVA)
- **State Management**: Pinia
- **Icons**: Lucide Vue

## Features

- Drag-and-drop image upload
- Multi-file selection support
- Step-by-step wizard interface
- Real-time job status polling
- Results display with confidence scores
- CSV export functionality
- Responsive design (mobile-friendly)
- Loading states and error handling

## Prerequisites

- Node.js 18+
- npm or pnpm
- Backend API running on `http://localhost:5000`

## Setup

1. Install dependencies:

```bash
cd frontend
npm install
```

2. Configure environment (optional):

```bash
cp .env.example .env
# Edit .env to change API_BASE if needed
```

3. Start development server:

```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Available Scripts

| Command | Description |
|---------|-------------|
| `npm run dev` | Start development server |
| `npm run build` | Build for production |
| `npm run preview` | Preview production build |
| `npm run generate` | Generate static site |
| `npm run lint` | Run ESLint |

## Project Structure

```
frontend/
├── assets/
│   └── css/
│       └── main.css          # TailwindCSS + shadcn theme
├── components/
│   ├── ui/                   # shadcn-vue components
│   │   ├── button/
│   │   ├── card/
│   │   ├── badge/
│   │   └── progress/
│   ├── ImageUploader.vue     # Drag-and-drop upload
│   ├── StepIndicator.vue     # Wizard progress
│   ├── JobStatus.vue         # Processing status
│   └── ResultsTable.vue      # Results display
├── composables/
│   └── useJobApi.ts          # API integration
├── lib/
│   └── utils.ts              # cn() utility
├── pages/
│   └── index.vue             # Main wizard page
├── stores/
│   └── job.ts                # Pinia store
├── types/
│   └── index.ts              # TypeScript types
├── app.vue                   # Root component
├── nuxt.config.ts            # Nuxt configuration
└── tailwind.config.ts        # TailwindCSS config
```

## User Flow

### Step 1: Upload
- Drag & drop images or click to browse
- Supports JPG, PNG, WebP (max 50MB each)
- Preview and remove individual images

### Step 2: Review
- Confirm selected images
- See total count before processing

### Step 3: Processing
- Real-time status updates (polling every 2s)
- Elapsed time display
- Option to cancel job

### Step 4: Results
- View labels with confidence scores
- Summary statistics (avg confidence, unique labels)
- Download results as CSV
- Start over with new images

## API Integration

The frontend connects to these backend endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/jobs` | POST | Create job + upload images |
| `/api/jobs/{id}/run` | POST | Start processing |
| `/api/jobs/{id}/cancel` | POST | Cancel job |
| `/api/jobs/{id}` | GET | Get status / download CSV |

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NUXT_PUBLIC_API_BASE` | `http://localhost:5000/api` | Backend API URL |

### Customization

- **Theme**: Edit CSS variables in `assets/css/main.css`
- **Colors**: Modify `tailwind.config.ts`
- **Components**: shadcn-vue components in `components/ui/`

## Building for Production

```bash
# Build
npm run build

# Preview locally
npm run preview

# Or generate static files
npm run generate
```

Output will be in `.output/` or `dist/` directory.

## Troubleshooting

### CORS Issues
If you get CORS errors, ensure the backend has CORS enabled or run both on the same domain.

### Connection Refused
Make sure the backend is running on port 5000:
```bash
cd ../backend
python run.py
```

### Images Not Uploading
- Check file size (max 50MB)
- Verify file type (JPG, PNG, WebP only)
- Check browser console for errors

## License

MIT
