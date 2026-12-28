# Dış zamanlayıcı

GitHub'ın zamanlanmış işleri saatlerce gecikebiliyor. Bu küçük Cloudflare Worker, günlük tahmini 06.12'de, canlı veri ve denetimi her saat başlatır. Kurulmazsa sistem çalışmaya devam eder, ancak sabah saati garanti edilmez.

1. GitHub → Settings → Developer settings → Fine-grained tokens → Generate new token. Repository access: **Only select repositories → meteo**. Permissions: **Actions → Read and write**. Başka yetki vermeyin.
2. Bu klasörde: `npx wrangler login`, ardından `npx wrangler deploy`.
3. `npx wrangler secret put GITHUB_TOKEN` komutunu çalıştırıp anahtarı istendiğinde yapıştırın.

Anahtarı depoya, bir dosyaya veya sohbete yazmayın. Süresi dolunca yalnız 1. ve 3. adımı yineleyin.
