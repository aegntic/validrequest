# VALID REQUEST Frontend
### reCONTACT // reCONNECT
**Advanced OSINT Contact Discovery Platform by ae.ltd**

Enterprise-grade OSINT Intelligence Platform - React TypeScript Frontend

## Features

- 🌙 Dark theme UI with Tailwind CSS
- 🔍 Real-time search with WebSocket updates
- 📊 Table and JSON view modes
- 📱 Fully responsive design
- 💾 Export functionality (JSON, CSV, PDF)
- 🕐 Search history tracking
- ⚡ Real-time status updates
- 🛡️ Error boundaries and loading states

## Prerequisites

- Node.js 16+ and npm
- Backend API running on port 8000

## Installation

1. Install dependencies:
```bash
npm install
```

2. Copy environment variables:
```bash
cp .env.example .env
```

3. Configure the API URL in `.env`:
```
REACT_APP_API_URL=http://localhost:8000
```

## Development

Start the development server:
```bash
npm start
```

The app will run on http://localhost:3000

## Building for Production

```bash
npm run build
```

The build output will be in the `build/` directory.

## Project Structure

```
src/
├── components/         # React components
│   ├── Header.tsx     # App header
│   ├── SearchForm.tsx # Search input form
│   ├── ResultsDisplay.tsx # Results container
│   ├── ResultsTable.tsx   # Table view
│   ├── ResultsJson.tsx    # JSON view
│   ├── SearchHistory.tsx  # Recent searches
│   ├── ErrorBoundary.tsx  # Error handling
│   └── LoadingState.tsx   # Loading indicator
├── services/          # API integration
│   └── api.ts        # API client
├── hooks/            # Custom React hooks
│   └── useWebSocket.ts # WebSocket connection
├── types.ts          # TypeScript types
├── App.tsx           # Main app component
├── index.tsx         # App entry point
└── index.css         # Global styles
```

## API Integration

The frontend connects to the backend API at:
- REST API: `http://localhost:8000/api/v1`
- WebSocket: `ws://localhost:8000/api/v1/ws`

### Endpoints Used

- `POST /api/v1/search` - Single contact search
- `POST /api/v1/bulk-search` - Multiple searches
- `GET /api/v1/search/{id}` - Get search results
- `GET /api/v1/export/{format}` - Export results
- `WS /api/v1/ws` - Real-time updates

## Technologies

- React 18 with TypeScript
- Tailwind CSS for styling
- Axios for API requests
- Lucide React for icons
- WebSocket for real-time updates