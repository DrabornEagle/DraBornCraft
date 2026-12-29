import { defineConfig } from 'vite';
export default defineConfig(({ command }) => ({
  base: './',
  define: { __BUILD__: JSON.stringify(process.env.DBC_BUILD || (command === 'serve' ? 'dev' : new Date().toISOString().slice(0, 16))) },
  build: {
    outDir: '../dist', emptyOutDir: true, target: 'es2022', assetsInlineLimit: 0, chunkSizeWarningLimit: 2000,
    rollupOptions: {
      input: { index: 'index.html' },
      output: { entryFileNames: 'js/[name].js', chunkFileNames: 'js/[name].js', assetFileNames: 'css/[name][extname]' }
    }
  }
}));
