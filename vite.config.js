import {defineConfig} from 'vite'

export default defineConfig({
  server: {
    fs: {deny:['.env','.env.*','**/*.{crt,pem}','**/.git/**','**/.cache/**']},
    watch: {ignored:['**/.cache/**']}
  }
})
