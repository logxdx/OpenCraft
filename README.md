# OpenCraft

OpenCraft is a web-based game inspired by [Infinite Craft](https://neal.fun/infinite-craft/), where you mix two elements to discover new ones. Combine fire, water, earth, air, and more to unlock unique creations!

## Features

- **Drag & Drop Crafting:** Mix elements by dragging them together.
- **Infinite Combinations:** Discover new items by combining existing ones.
- **Smart Suggestions:** The backend uses AI to generate creative results and emojis for new combinations.
- **Persistent Progress:** Your discovered resources are saved locally.

## Getting Started

### Prerequisites

- Node.js (for frontend)
- Python 3.8+ (for backend)
- [uv](https://github.com/astral-sh/uv) (for Python environment management)
- OpenAI API key (optional, defaults to pollinations proxy)

### Installation

1. Clone the repository:

   ```sh
   git clone https://github.com/yourusername/opencraft.git
   cd opencraft
   ```

2. Run the setup script:

   - On Windows:
     ```sh
     run_all.bat
     ```
   - On macOS/Linux:
     ```sh
     ./run_all.sh
     ```

This will install dependencies and start both backend and frontend servers in separate terminals.

### Usage

- Open [http://localhost:5173](http://localhost:5173) in your browser.
- Drag elements from the resource list into the crafting area.
- Combine two elements to create a new one.
- Newly discovered elements are added to your resource list.

## Project Structure

- **frontend/**: Vue 3 + Vite client app
- **backend/**: FastAPI server with OpenAI integration

## Customization

- Add new base elements in [`useResourcesStore`](frontend/src/stores/useResourcesStore.ts).
- Change backend logic in [`app.py`](backend/app.py).

## License

MIT

---

Inspired by Infinite Craft.