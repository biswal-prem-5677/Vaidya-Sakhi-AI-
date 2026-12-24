const { defineConfig, devices } = require("@playwright/test");
const PORT = 8790;
module.exports = defineConfig({
  testDir: ".",
  testMatch: /.*\.spec\.js/,
  timeout: 30000,
  retries: 1,
  reporter: [["list"], ["github"]],
  use: { baseURL: `http://127.0.0.1:${PORT}`, trace: "off" },
  webServer: {
    command: `python run_demo.py --no-browser --port ${PORT}`,
    cwd: "../..",
    url: `http://127.0.0.1:${PORT}/healthz`,
    reuseExistingServer: false,
    env: { VSAI_RATE_PER_MIN: "5000", VSAI_RATE_FAST_PER_MIN: "5000" },
    timeout: 60000,
  },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"] } },
    { name: "firefox", use: { ...devices["Desktop Firefox"] } },
    { name: "webkit", use: { ...devices["Desktop Safari"] } },
    { name: "mobile-chrome", use: { ...devices["Pixel 7"] } },
    { name: "mobile-safari", use: { ...devices["iPhone 14"] } },
  ],
});
