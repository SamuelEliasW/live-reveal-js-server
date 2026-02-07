# Reveal.js Presentation Server

A FastAPI-based server for serving reveal.js presentations from Markdown files with live reloading, image processing, and embedded configuration support.

## Story to the project

I am a big believer in self-hosting, not only does it save money, but it keeps your data secure and under your control.

For a long time, I wanted to move away from traditional presentation software and simplify my workflow. When I discovered Reveal.js, I knew it was the perfect framework for the job. The only problem was that it usually requires the entire framework to be bundled with the presentation, making it difficult to store simple presentation files in a knowledge base like Obsidian.

I built this Live-Server to bridge that gap. It allows you to take any Markdown file on your computer and turn it into a professional presentation instantly, keeping your files as portable and independent as any other note in your vault.

## Features

- **Markdown-based presentations**: Write your slides in any Markdown
- **Live reloading**: Automatically refreshes when the Markdown file changes
- **Image processing**: Automatically handles image paths and copies them to a temp directory

---

## Limitations
As this server interacts directly with your local file system, there are a few built-in constraints to keep in mind:

1. Local Access Only: The server is designed to access files on the machine it is running on. It cannot fetch images or Markdown files from remote URLs or external cloud storage.

2. Temporary Image Storage: To serve images correctly within the presentation, files are copied to a temporary directory. This directory is automatically purged when the server session ends.

3. Path History: The interface remembers the last five file paths entered for quick access. Please note that if you move or rename your Markdown file, the stored path will become invalid.

## Requirements

### System Requirements

- **Python** >= 3.10
- **Node.js** >= 18.0.0 (for building reveal.js assets)

### Python Dependencies

Install the required Python packages:

```bash
pip install fastapi uvicorn watchfiles
```

Or create a `requirements.txt` file:

```txt
fastapi>=0.100.0
uvicorn>=0.23.0
watchfiles>=0.20.0
```

Then install with:

```bash
pip install -r requirements.txt
```

### Node.js Dependencies (for building)

If you need to rebuild the reveal.js assets:

```bash
npm install
npm run build
```

---

## Quick Start

### Running Manually

```bash
python server.py
```

The server will start at `http://127.0.0.1:8000`

### Usage

1. Open `http://127.0.0.1:8000` in your browser
2. Enter the path to your Markdown presentation file
    - Images included will automatically be downloaded into a temporary folder (will be deleted at end)
3. Click "View Presentation" to start

---

## Systemd Service Setup

To run the server as a system service using `systemctl`:

### 1. Create the Service File

Create a new service file:

```bash
sudo nano /etc/systemd/system/reveal-server.service
```

Add the following content (adjust paths as needed):

```ini
[Unit]
Description=Reveal.js Presentation Server
After=network.target

[Service]
Type=simple
User=<YOUR_USERNAME>
Group=<YOUR_USERNAME>
WorkingDirectory=/path/to/server/live-reveal-js-server
ExecStart=/usr/bin/python3 server.py
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

> **Note**: Replace `YOUR_USERNAME` with your actual username.

### 2. Enable and Start the Service

```bash
# Reload systemd to recognize the new service
sudo systemctl daemon-reload

# Enable the service to start on boot
sudo systemctl enable reveal-server

# Start the service
sudo systemctl start reveal-server
```

### 3. Managing the Service

```bash
# Check status
sudo systemctl status reveal-server

# View logs
sudo journalctl -u reveal-server -f

# Stop the service
sudo systemctl stop reveal-server

# Restart the service
sudo systemctl restart reveal-server

# Disable auto-start on boot
sudo systemctl disable reveal-server
```

---

## Configuration

### Making a Presentation
The needed configuration files for a new presentation are:
- **config.js**: Here the default configuration for the server is placed. Make sure when changing any parameters that the markdown comment follows the same syntax to overwrite it!
- **server_design.css**: Here resides the design of your presentation.
- **server_functionality.js**: The funcionality needed for making your presentation don't seem static.

### Embedded Configuration in Markdown

You can embed configuration directly in your Markdown file using an HTML comment:

```markdown
<!--config
const iconConfig = {
    section1: {"slides": [0, 1], "icon": "fa-solid fa-rocket", "title": "Introduction"},
    section2: {"slides": [2, 3], "icon": "fa-solid fa-microchip", "title": "Architecture"},
    ...
}
-->


# My Presentation

---

## Slide 1
Content here...
```

Currently you can configure:
- Icon (from [Font-Awesome](https://fontawesome.com/))
- On which slides the icon is the main-icon used
- An alternative title

> You can also check template.md for how
> to make a presentation!
### Server Configuration

The server runs on:
- **Host**: `127.0.0.1`
- **Port**: `8000`

To change these, modify the `uvicorn.run()` call in `server.py`:

```python
uvicorn.run(app, host="127.0.0.1", port=8000)
```

---

## Project Structure

```
07_RevealServer/
├── server.py              # Main FastAPI server
├── image_processor.py     # Image handling utilities
├── config.js              # Reveal.js configuration
├── server_design.css      # Custom presentation styles
├── server_functionality.js # Client-side functionality
├── index.html             # Presentation template
├── pick_presentation.html # Start page
├── Template.md            # Example presentation template
├── css/                   # Reveal.js stylesheets
├── js/                    # Reveal.js JavaScript
├── plugin/                # Reveal.js plugins
└── dist/                  # Built reveal.js assets
```

---

## Troubleshooting

### Service won't start

1. Check the logs: `sudo journalctl -u reveal-server -e`
2. Verify Python path: `which python3`
3. Ensure all dependencies are installed
4. Check file permissions

### Port already in use

Change the port in `server.py` or kill the existing process:

```bash
sudo lsof -i :8000
kill -9 <PID>
```

### Images not loading

- Ensure image paths in your Markdown are relative to the Markdown file location
- Check the server logs for "Image not found" warnings

---

## License

MIT License - Based on [reveal.js](https://revealjs.com) by Hakim El Hattab



<a href="https://www.buymeacoffee.com/ThatOneSchmu" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 60px !important;width: 217px !important;" ></a>