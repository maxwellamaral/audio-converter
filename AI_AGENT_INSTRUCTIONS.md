# AI Agent Instructions - Audio Converter Project

## Project Overview

This is an M4A to MP3 audio converter web application with real-time progress tracking. The system consists of:

- **Backend**: Python/FastAPI with FFmpeg for audio conversion
- **Frontend**: Vue.js 3 with modern UI/UX
- **Communication**: REST API + WebSocket for real-time updates
- **Deployment**: Docker containers with docker-compose

## Architecture

### Backend Architecture

```
FastAPI Application
├── main.py - Application entry point, CORS, health checks
├── routes.py - API endpoints (upload, convert, download, WebSocket)
├── converter.py - Audio conversion logic using FFmpeg
├── websocket_manager.py - WebSocket connection management
└── models.py - Pydantic models for validation
```

**Key Components:**

1. **Audio Converter** (`converter.py`)
   - Uses FFmpeg for M4A → MP3 conversion
   - Extracts metadata (channels, sample rate, duration)
   - Provides async generator for progress updates
   - Preserves original audio parameters

2. **WebSocket Manager** (`websocket_manager.py`)
   - Manages active connections
   - Broadcasts progress updates to specific clients
   - Handles connection lifecycle

3. **API Routes** (`routes.py`)
   - File upload with validation
   - Conversion initiation
   - WebSocket endpoint for real-time progress
   - File download
   - Cleanup endpoint

### Frontend Architecture

```
Vue.js 3 Application
├── App.vue - Main application component
├── components/
│   ├── FileUploader.vue - Drag-and-drop file upload
│   ├── ConversionProgress.vue - Progress tracking with WebSocket
│   └── ThemeToggle.vue - Dark/Light theme switcher
└── services/
    ├── api.js - Axios-based API client
    └── websocket.js - WebSocket connection management
```

**Key Features:**

1. **File Upload**
   - Drag-and-drop support
   - File validation (M4A only, max 100MB)
   - Visual feedback

2. **Real-time Progress**
   - WebSocket connection for live updates
   - Progress bar with percentage
   - Elapsed and estimated remaining time
   - Detailed logs display

3. **Theme System**
   - CSS variables for theming
   - localStorage persistence
   - System preference detection

## Code Conventions

### Python (Backend)

- **Style**: PEP 8
- **Type Hints**: Use type hints for function parameters and returns
- **Async/Await**: Use async functions for I/O operations
- **Error Handling**: Raise HTTPException with appropriate status codes
- **Docstrings**: Use triple-quoted strings for module and function documentation

**Example:**

```python
async def convert_audio(
    self,
    input_path: Path,
    output_path: Path,
    metadata: Dict
) -> AsyncGenerator[Dict, None]:
    """
    Convert M4A to MP3 with progress tracking

    Args:
        input_path: Path to input M4A file
        output_path: Path for output MP3 file
        metadata: Audio metadata dictionary

    Yields:
        Progress updates as dictionaries
    """
```

### JavaScript/Vue (Frontend)

- **Style**: Standard JavaScript with ES6+
- **Components**: Composition API with `<script setup>` or setup() function
- **Naming**: PascalCase for components, camelCase for variables/functions
- **Props/Emits**: Always define props and emits explicitly
- **Error Handling**: Try-catch blocks with user-friendly error messages

**Example:**

```javascript
export default {
  name: "ComponentName",
  props: {
    fileId: {
      type: String,
      required: true,
    },
  },
  emits: ["event-name"],
  setup(props, { emit }) {
    // Component logic
  },
};
```

### CSS

- **Variables**: Use CSS custom properties for theming
- **Naming**: BEM-like naming for classes
- **Responsive**: Mobile-first approach
- **Animations**: Smooth transitions (0.3s ease)

## Testing Guidelines

### Backend Tests (pytest)

**Structure:**

- `conftest.py` - Fixtures and test configuration
- `test_*.py` - Test modules

**Fixtures:**

- `client` - FastAPI TestClient
- `temp_dir` - Temporary directory for test files
- `converter` - AudioConverter instance
- `sample_m4a_file` - Generated test audio file

**Test Categories:**

1. Unit tests - Individual functions
2. Integration tests - API endpoints
3. WebSocket tests - Real-time communication

**Running Tests:**

```bash
# All tests
uv run pytest

# With coverage
uv run pytest --cov=src/backend --cov-report=html

# Specific test
uv run pytest src/backend/tests/test_converter.py::TestAudioConverter::test_get_audio_metadata -v
```

## Common Tasks

### Adding a New API Endpoint

1. Define Pydantic models in `models.py`
2. Create route function in `routes.py`
3. Add route to router
4. Write tests in `test_routes.py`
5. Update API documentation in README

### Adding a New Frontend Component

1. Create `.vue` file in `src/components/`
2. Define props and emits
3. Implement component logic
4. Add scoped styles
5. Import and use in parent component

### Modifying Conversion Logic

1. Update `converter.py`
2. Ensure backward compatibility
3. Update tests in `test_converter.py`
4. Test with real audio files
5. Update documentation

### Changing WebSocket Protocol

1. Update message format in `models.py`
2. Modify `websocket_manager.py` sender
3. Update `routes.py` WebSocket handler
4. Update frontend `websocket.js`
5. Update `ConversionProgress.vue` handler
6. Test end-to-end communication

## Docker Deployment

### Building Images

```bash
# Build backend
docker build -f Dockerfile.backend -t audio-converter-backend .

# Build frontend
docker build -f Dockerfile.frontend -t audio-converter-frontend .
```

### Running with Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

### Environment Variables

Backend:

- `PYTHONUNBUFFERED=1` - Ensure logs are visible

Frontend (build time):

- None required (uses nginx proxy)

## Debugging

### Backend Debugging

1. **Enable verbose logging:**

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

2. **Check FFmpeg output:**

```python
# In converter.py, print stderr
stderr = await process.stderr.read()
print(stderr.decode())
```

3. **Test WebSocket manually:**

```python
# Use websocat or similar tool
websocat ws://localhost:8000/ws/test_client
```

### Frontend Debugging

1. **Vue DevTools**: Install browser extension
2. **Console Logging**: Check browser console (F12)
3. **Network Tab**: Monitor API calls and WebSocket
4. **Vue Warnings**: Enable in development mode

## Performance Considerations

### Backend

- Use async/await for I/O operations
- Stream large files instead of loading into memory
- Clean up temporary files after conversion
- Limit concurrent conversions if needed

### Frontend

- Lazy load components if app grows
- Debounce user inputs
- Use virtual scrolling for large log lists
- Optimize re-renders with computed properties

## Security Considerations

1. **File Upload**
   - Validate file extensions
   - Limit file size (currently 100MB)
   - Sanitize filenames
   - Store in temporary directory

2. **API**
   - CORS configured for specific origins
   - No authentication (add if needed)
   - Rate limiting (consider adding)

3. **Docker**
   - Run as non-root user (consider adding)
   - Limit container resources
   - Use specific image versions

## Troubleshooting

### FFmpeg Not Found

**Symptom**: Conversion fails with "FFmpeg not found"

**Solution**:

```bash
# Check if FFmpeg is installed
ffmpeg -version

# Install if missing (Ubuntu)
sudo apt-get install ffmpeg

# In Docker, it's included in Dockerfile.backend
```

### WebSocket Connection Failed

**Symptom**: Progress updates not appearing

**Solution**:

1. Check backend is running: `curl http://localhost:8000/health`
2. Verify WebSocket URL in browser console
3. Check CORS settings in `main.py`
4. Ensure nginx proxy is configured correctly

### Port Already in Use

**Symptom**: Cannot start Docker containers

**Solution**:

```bash
# Check what's using the port
lsof -i :8000  # Backend
lsof -i :80    # Frontend

# Change ports in docker-compose.yml
```

## Future Enhancements

Potential improvements for AI agents to consider:

1. **Batch Processing**: Convert multiple files at once
2. **Format Support**: Add more input/output formats
3. **Audio Quality**: Configurable bitrate and quality settings
4. **User Accounts**: Authentication and file history
5. **Cloud Storage**: S3/GCS integration
6. **Progress Persistence**: Resume interrupted conversions
7. **Advanced Options**: Trim, normalize, effects
8. **Mobile App**: React Native or Flutter version

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Vue.js 3 Documentation](https://vuejs.org/)
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)
- [WebSocket Protocol](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)
- [Docker Documentation](https://docs.docker.com/)
- [pytest Documentation](https://docs.pytest.org/)

## Contact and Support

For questions or issues:

1. Check this documentation first
2. Review existing tests for examples
3. Check logs for error messages
4. Consult the README.md for user-facing documentation

---

**Remember**: Always test changes locally before deploying, write tests for new features, and update documentation when modifying functionality.
