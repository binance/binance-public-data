# Preview spot kline CSVs across the timestamp change

Use this to check dates before importing an archive. Extract one spot
`klines` ZIP first. The viewer accepts a plain 12-column CSV with or without
an open-time header. Use spot data only. Coin-margined contracts, for
example, use different volume units.

Copy `index.html` to an empty directory and run these commands there
with Node.js 22.12+.

```sh
npm init -y
npm install vite@6 https://github.com/OpenByteInc/dinger-charts/releases/download/v0.1.0/dinger-charts-0.1.0.tgz
npx vite
```

Open the local URL in a WebGL 2 browser and choose the extracted CSV.
The file is read into browser memory and stays local. Start with a daily
file. The page checks and plots only the last 1,000 rows.

To check the unit conversion, open a December 2024 file and then a
January 2025 file. The date range should show the correct UTC month for
both. The viewer converts 16-digit microseconds to milliseconds and leaves
13-digit timestamps unchanged. It uses base volume from column 6.
Dinger Charts estimates the distribution within each candle's price range.
