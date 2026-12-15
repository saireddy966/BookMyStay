import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig(({ mode }) => {
  const { BOOKMYSTAY_API_TARGET: target } = loadEnv(mode, process.cwd(), 'BOOKMYSTAY_')
  const proxy = target ? Object.fromEntries(
    ['/api', '/media', '/admin', '/static'].map(path => [path, { target }]),
  ) : undefined
  return {
    plugins: [react()],
    server: { port: 5173, strictPort: true, proxy },
    preview: { proxy },
  }
})
