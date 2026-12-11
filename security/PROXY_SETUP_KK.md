# Прокси-серверді браузерге баптау (12-дәріс тапсырмасы, 18-тапсырма)

Барлық тексеру тек локалды QonaqHub жүйесіне жүргізіледі.

## 1-нұсқа: локалды OWASP ZAP (8080) + Chrome
1. `ZAP.app` ашу → *Tools → Options → Network → Local Servers/Proxies*: Address `127.0.0.1`, Port `8080`.
2. Жүйе баптауларын өзгертпеу үшін Chrome-ды бөлек профильмен ашу:
   ```bash
   open -na "Google Chrome" --args --user-data-dir=/tmp/qonaqhub-zap-profile \
        --proxy-server="http://127.0.0.1:8080" --proxy-bypass-list="<-loopback>" http://localhost:5173
   ```
   `<-loopback>` — Chrome әдепкіде localhost-ты проксиден өткізбейді; бұл ереже оны проксиге жібереді.
3. HTTPS сайттар үшін: ZAP → *Options → Network → Server Certificates → Save* → Chrome профиліне импорттау (тек тест профилі).
4. ZAP-та *History*, *Sites*, *Alerts* қойындыларын ашып, QonaqHub сұрауларын көрсету.

## 2-нұсқа: ZAP Docker-де (8090) + басқа браузер
```bash
python security/run_zap.py proxy-up       # docker compose --profile security up -d zap  → 127.0.0.1:8090
python security/run_zap.py proxy-check    # прокси арқылы сұраулар + ZAP History/Sites/Alerts → reports/security/zap_proxy_check.json
```
* Контейнер хостқа `host.docker.internal` арқылы қосылады, сондықтан браузерде `http://host.docker.internal:5173` немесе `:8000/docs` ашыңыз.
* **Safari** macOS жүйелік проксиін қолданады: *System Settings → Network → Wi-Fi → Details → Proxies → Web Proxy (HTTP)* = `127.0.0.1:8090`.
  Бұл жүйелік баптау — оны тек сіз өзгерте аласыз (**Requires Manual Action**). Firefox болса: *Settings → Network Settings → Manual proxy* (тек Firefox-қа әсер етеді).
* Apple Silicon: `ghcr.io/zaproxy/zaproxy:stable` образы arm64-ті қолдайды.

## Баптауларды қалпына келтіру
1. Chrome: бөлек профильді жабу және жою — `rm -rf /tmp/qonaqhub-zap-profile` (негізгі профиль өзгермейді).
2. Safari/macOS: *Web Proxy (HTTP)* және *Secure Web Proxy* белгілерін алып тастау → *OK* → *Apply*.
3. Firefox: *Network Settings → No proxy / Use system proxy settings*.
4. Docker ZAP: `python security/run_zap.py proxy-down` (тек qonaqhub-zap-proxy контейнері тоқтайды).
5. ZAP Desktop: жабу; ZAP CA сертификатын импорттаған болсаңыз — браузер сертификаттарынан жою.
