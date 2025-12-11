# Tabler Setup Instructions

## Download Tabler Template

1. Visit: https://github.com/tabler/tabler/releases/latest
2. Download the latest `tabler-[version].zip` file
3. Extract the following files to this directory:

### Required Files:
```
public/assets/tabler/
├── css/
│   └── tabler.min.css
├── js/
│   └── tabler.min.js
└── fonts/
    └── (Tabler icons fonts)
```

### Or use CDN (already configured in HTML):
The HTML files are configured to use Tabler CDN by default:
- CSS: https://cdn.jsdelivr.net/npm/@tabler/core@latest/dist/css/tabler.min.css
- JS: https://cdn.jsdelivr.net/npm/@tabler/core@latest/dist/js/tabler.min.js
- Icons: https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@latest/tabler-icons.min.css

## Alternative: npm install (if needed)
```bash
npm install @tabler/core @tabler/icons-webfont
```

Then copy files from `node_modules/@tabler/` to `public/assets/tabler/`
