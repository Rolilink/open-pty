import {defineConfig} from 'vite'

export default defineConfig({
  server: {
    fs: {deny:['.env','.env.*','**/*.{crt,pem}','**/.git/**','**/.cache/**','**/models/**/*.{jpg,JPG,jpeg,JPEG,png,webp,html,json,py}']},
    watch: {ignored:['**/.cache/**','**/models/**/*.{jpg,JPG,jpeg,JPEG,png,webp,html,json,py}']}
  }
})
