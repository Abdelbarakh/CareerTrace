import { defineConfig } from 'vite';
// One local self-contained production bundle; compatible with GitHub Pages,
// Python desktop server, Android WebView and the existing Content Security Policy.
export default defineConfig({
  define:{'process.env.NODE_ENV': JSON.stringify('production')},
  build:{outDir:'build/react',emptyOutDir:true, target:'es2020', sourcemap:false,
    lib:{entry:'frontend/dashboard.jsx',name:'CareerTraceUI',formats:['iife'],fileName:()=> 'react-ui.js'},
    minify:true}
});
