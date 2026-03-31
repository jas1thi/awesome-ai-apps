# README Generator AI

![Python](https://img.shields.io/badge/python-3.9+-blue.svg) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

A developer-focused Streamlit application that generates professional, badge-rich README.md files in seconds -- manually or with AI assistance.

## Features

- **Two Input Modes**: Manual form-based input or AI-powered generation from a project description
- **Live Preview**: See your README rendered in real-time as you fill in fields
- **Badge Generator**: 30+ shields.io badge templates organized by category (build, coverage, license, Python version, frameworks, and more)
- **Template Styles**: Choose from Minimal, Standard, Detailed, or Enterprise templates
- **Section Toggles**: Enable or disable individual README sections via the sidebar
- **Tech Stack Selector**: Checkboxes for popular languages, frameworks, databases, and cloud platforms
- **API Reference Table**: Auto-formatted endpoint tables from simple text input
- **Export Options**: Download as `.md` file or copy raw Markdown
- **Dark GitHub-Style UI**: Custom CSS with monospace fonts and a developer-friendly color palette
- **No API Key Required**: Manual mode works entirely offline; AI mode uses OpenAI

## Tech Stack

- Python 3.9+
- Streamlit
- OpenAI API (optional, for AI mode)
- python-dotenv

## Prerequisites

- Python 3.9 or higher
- An OpenAI API key (only if you want to use AI-powered generation)

## Installation

```bash
# Clone the repository
git clone https://github.com/jaswanthiboyapati/readme-generator.git
cd readme-generator

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables (optional, for AI mode)
cp .env.example .env
# Edit .env and add your OpenAI API key
```

## Usage

```bash
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

### Manual Mode

1. Fill in the project details in the left panel (name, description, tech stack, features, etc.)
2. Select badges from the categorized badge picker
3. Choose a template style and toggle sections in the sidebar
4. Preview the rendered README in real-time on the right panel
5. Download the `.md` file or copy the raw Markdown

### AI-Powered Mode

1. Paste a project description or code snippet into the text area
2. Select an output template style
3. Click **Generate README with AI**
4. Review, edit, and export the result

## Project Structure

```
readme-generator/
├── app.py              # Main Streamlit application
├── badges.py           # 30+ shields.io badge templates by category
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
└── README.md           # This file
```

## Configuration

```env
# Required only for AI-powered mode
OPENAI_API_KEY=sk-your-api-key-here
```

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Author

**Jaswanthi Boyapati**

- GitHub: [@jaswanthiboyapati](https://github.com/jaswanthiboyapati)
