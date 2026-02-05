# RodSafe Frontend

Next.js frontend for the RodSafe bike safety rod detection system. See the [root README](../README.md) for full project documentation.

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript (strict mode)
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui (Radix primitives)
- **Data Fetching**: TanStack React Query
- **State Management**: Zustand

## Quick Start

**Recommended:** Use Docker Compose from the project root (see [root README](../README.md)).

### Local Development

```bash
# Install dependencies
npm install

# Copy environment config
cp .env.local.example .env.local

# Start development server (requires backend running at localhost:8000)
npm run dev
```

Open http://localhost:3000 in your browser.

### Environment Variables

```bash
# .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Note:** `NEXT_PUBLIC_*` variables are embedded at build time.

## Pages

| Route | Description |
|-------|-------------|
| `/` | Dashboard with system status |
| `/inference` | Upload images for detection |
| `/training` | Training configuration (stub) |
| `/models` | View and switch models |
| `/metrics` | Performance charts |

## Project Structure

```
frontend/
├── app/                    # Next.js App Router pages
├── components/
│   ├── layout/             # Header, sidebar
│   ├── inference/          # File upload, controls, canvas
│   ├── training/           # Job cards, training form
│   ├── models/             # Model cards, selector
│   ├── metrics/            # Metric cards, charts
│   └── ui/                 # shadcn/ui primitives
└── lib/
    ├── api/                # API client
    ├── hooks/              # React Query hooks
    ├── store/              # Zustand stores
    └── types/              # TypeScript interfaces
```

## Development

```bash
npm run dev      # Development server
npm run build    # Production build
npm run lint     # Lint code
```

## Docker

**Recommended:** Use Docker Compose from the project root.

```bash
# Standalone build
docker build --build-arg NEXT_PUBLIC_API_URL=http://localhost:8000 -t rodsafe-frontend .
docker run -p 3000:3000 rodsafe-frontend
```

## License

MIT License - See [root LICENSE](../README.md#license)
