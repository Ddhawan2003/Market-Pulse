const fs = require('fs')
const path = require('path')

// Load the monorepo root .env so Next.js can see all vars when run from /frontend
const rootEnv = path.resolve(__dirname, '../.env')
if (fs.existsSync(rootEnv)) {
  for (const line of fs.readFileSync(rootEnv, 'utf-8').split('\n')) {
    const trimmed = line.trim()
    if (!trimmed || trimmed.startsWith('#')) continue
    const eq = trimmed.indexOf('=')
    if (eq === -1) continue
    const key = trimmed.slice(0, eq).trim()
    const val = trimmed.slice(eq + 1).trim()
    if (!(key in process.env)) process.env[key] = val
  }
}

/** @type {import('next').NextConfig} */
const nextConfig = {}

module.exports = nextConfig
