# Guía Operativa: Cómo Lanzar y Monetizar MarginStack ($0 USD, 100% Faceless)

Bienvenido a **MarginStack**, tu negocio web *faceless* en inglés orientado al mercado global de creadores, freelancers y fundadores SaaS (uno de los nichos con comisiones recurrentes y RPM más altos de internet).

Todo el sistema ya está compilado, verificado y listo para desplegarse con **$0 USD de presupuesto**.

---

## 1. Qué Tienes Construido y Tus 3 Fuentes de Ingresos Pasivos

1. **Motor Web de SEO Programático (`dist/` — 218 páginas interactivas en inglés)**
   - Calculadoras en tiempo real donde creadores y negocios comparan cuánto dinero pierden en comisiones (`Substack vs Beehiiv`, `Gumroad vs Lemon Squeezy`, `Gumroad vs Payhip`, `Patreon vs Skool`, `Zapier vs Make`, `Fiverr vs Contra`, `Shopify vs WooCommerce`, etc.).
   - Cada calculadora actualiza dinámicamente el botón de acción mostrando exactamente cuántos miles de dólares al año ahorra el usuario al cambiarse a la plataforma ganadora (con tu enlace de afiliado).
2. **Producto Digital Propio de $19 USD (`products/Creator_Margin_OS_2027_Gumroad_Bundle.zip`)**
   - Un paquete financiero listo para vender desde el **Día 1** en Gumroad o Payhip ($0/mes de costo fijo): incluye 3 plantillas CSV con fórmulas vivas para Google Sheets / Excel + el *Zero-Leak Migration Playbook* + portada SVG + textos de venta en inglés listos para copiar y pegar.
3. **Fábrica de Tráfico Faceless (`marketing_assets/`)**
   - 12 tarjetas infográficas verticales SVG (`1080x1350`), 12 posts con matemáticas transparentes para Reddit, 12 guiones de 30 segundos para TikTok / YouTube Shorts / Reels (solo grabando pantalla + voz IA gratuita), y un calendario de 30 días para X / Threads / Pinterest.

---

## 2. Paso 1: Previsualizar Tu Sitio Localmente (1 Minuto)

Puedes abrir el sitio completo en tu navegador ahora mismo ejecutando:

```bash
python3 -m http.server 8080 --directory /home/cesar/antigravity/marginstack/dist
```

Luego abre `http://localhost:8080` en tu navegador y prueba mover los *sliders* o cambiar entre impacto mensual, a 1 año y a 3 años.

---

## 3. Paso 2: Desplegar el Sitio en Internet 100% Gratis ($0/mes)

La mejor opción gratuita (ancho de banda ilimitado, SSL automático, CDN global ultra rápido y código fuente privado) es **Cloudflare Pages + GitHub Privado**:

1. Crea una cuenta gratuita en GitHub (si no tienes una) y crea un repositorio **Privado** llamado `marginstack`.
2. Inicializa y sube este directorio:
   ```bash
   cd /home/cesar/antigravity/marginstack
   git init -b main
   git add .
   git commit -m "Initial launch of MarginStack 2027"
   git remote add origin https://github.com/TU_USUARIO/marginstack.git
   git push -u origin main
   ```
3. Crea una cuenta gratuita en **Cloudflare** -> ve a **Workers & Pages** -> **Create** -> pestaña **Pages** -> **Connect to Git**.
4. Selecciona tu repositorio `marginstack` y configura:
   - **Project name**: `marginstack` (o el subdominio disponible que prefieras, ej. `marginstack.pages.dev`)
   - **Build command**: `python3 build.py`
   - **Build output directory**: `dist`
5. Haz clic en **Save and Deploy**. En ~30 segundos tu sitio estará en vivo para todo el mundo con HTTPS.
6. Si el subdominio que te asigne Cloudflare es distinto a `https://marginstack.pages.dev`, actualiza `"domain"` en `config/monetization.json`, haz commit y push para que `sitemap.xml`, `robots.txt` y las URLs canónicas apunten a tu URL exacta.

*(Alternativa sin Cloudflare: el proyecto ya incluye `.github/workflows/deploy-pages.yml` para desplegarse gratis en GitHub Pages con un clic).*

---

## 4. Paso 3: Publicar Tu Producto Digital de $19 en 10 Minutos ($0 Costo)

Antes incluso de esperar aprobaciones de afiliados, activa tu caja registradora propia hoy:

1. Crea una cuenta gratuita en **Gumroad.com** o **Payhip.com** ($0/mes; solo cobran comisión cuando vendes).
2. Crea un nuevo *Digital Product* con precio **$19 USD**.
3. Sube el archivo ya empaquetado:
   `products/Creator_Margin_OS_2027_Gumroad_Bundle.zip`
4. Abre `products/creator-margin-os-2027/marketing/GUMROAD_LISTING_COPY.md` y copia/pega el título, resumen, descripción y etiquetas en inglés.
5. Usa `products/creator-margin-os-2027/marketing/product_cover_1280x720.svg` como portada (puedes exportarla a PNG o tomarle captura limpia a 1280×720).
6. Copia el enlace público de tu producto en Gumroad/Payhip y pégalo en `config/monetization.json` dentro de:
   ```json
   "gumroad_url_override": "https://tuusuario.gumroad.com/l/margin-os-2027"
   ```
7. Ejecuta `python3 build.py` (o `git commit && git push`). Ahora las **218 páginas** de tu web enviarán compradores directo a tu checkout de $19.

---

## 5. Paso 4: Registrarte en los Programas de Afiliados que Más Pagan

Una vez que tu sitio esté publicado en su URL `.pages.dev` (ya incluye `/affiliate-disclosure/`, `/privacy/`, `/terms/` y `/about/` para que te aprueben fácilmente), regístrate gratis en estos programas prioritarios:

| Plataforma | Comisión Pasiva | Por qué convierte altísimo en MarginStack | Portal de Registro |
|---|---|---|---|
| **Skool** | **40% recurrente DE POR VIDA** | Un solo referido en plan Pro ($99/mes) te paga ~$39/mes todos los meses mientras siga activo. Gana contra Patreon. | `https://www.skool.com/affiliates` |
| **Beehiiv** | **50% recurrente por 12 meses** | Gana por goleada contra el 10% de Substack a partir de $500/mes. | `https://www.beehiiv.com/partners` |
| **Framer** | **50% recurrente por 12 meses** | 0% comisión por transacción frente a constructores con recargo. | `https://www.framer.com/affiliates/` |
| **Webflow** | **50% recurrente por 12 meses** | Muy buscado por agencias y tiendas de diseño. | `https://webflow.com/affiliates` |
| **Thinkific** | **30% recurrente de por vida** | Plan desde $36/mes con 0% comisión (vence a Teachable Starter). | `https://www.thinkific.com/affiliates/` |
| **Kit (ConvertKit)** | **30% recurrente por 24 meses** | Excelente para creadores con embudos de email. | `https://kit.com/affiliates` |
| **Podia / Kajabi** | **30% recurrente** | Alternativas todo-en-uno para cursos y descargas. | `https://www.podia.com/affiliates` |
| **Make.com** | **20% recurrente por 24 meses** | Cuesta 70%–85% menos que Zapier; conversión altísima en nicho IA/SaaS. | `https://www.make.com/en/partners/affiliates` |
| **n8n Cloud** | **30% recurrente por 12 meses** | Cobra por ejecución completa y no por paso; favorito en automatización IA. | `https://n8n.io/affiliates/` |
| **Payhip** | **Hasta 50% comisión** | La alternativa económica #1 en tus calculadoras de Gumroad. | `https://payhip.com/affiliates` |
| **Hostinger** | **Hasta 60% CPA ($60–$150/venta)** | Gana como opción de menor costo fijo en E-Commerce (`WooCommerce`). | `https://www.hostinger.com/affiliates` |
| **Shopify** | **Hasta $150 USD por tienda** | Altísimo pago por referido comercial. | `https://www.shopify.com/affiliates` |

**Cómo activar cada enlace aprobado:**
Abre `config/monetization.json`, reemplaza el campo `"url"` de esa plataforma por tu enlace de afiliado real, y vuelve a correr `python3 build.py && python3 scripts/verify_site.py` (o haz `git push`).

---

## 6. Paso 5: Indexación en Google, Bing y Motores de IA (Día 1)

1. **Bing Webmaster Tools (`bing.com/webmasters`) — ¡Hacer primero!**:
   - Bing indexa sitios nuevos muchísimo más rápido que Google y alimenta las respuestas web de **ChatGPT Search**, Copilot y DuckDuckGo.
   - Verifica tu sitio y envía `https://TU_DOMINIO/sitemap.xml`.
2. **Google Search Console (`search.google.com/search-console`)**:
   - Verifica tu propiedad, envía `https://TU_DOMINIO/sitemap.xml` y usa la barra "Inspección de URLs" para solicitar indexación manual de tu portada `/` y de tus 5 comparativas principales (`/compare/substack-vs-beehiiv-calculator/`, `/compare/gumroad-vs-payhip-calculator/`, `/compare/patreon-vs-skool-calculator/`, `/compare/zapier-vs-make-calculator/`, `/compare/fiverr-vs-contra-calculator/`).
3. **Visibilidad en ChatGPT / Perplexity / Claude (`llms.txt`)**:
   - Tu sitio ya genera automáticamente `/llms.txt` y `/llms-full.txt` con el índice matemático completo para que los asistentes de IA citen tus calculadoras.

---

## 7. Rutina Faceless de 15 Minutos al Día (Tráfico Orgánico Rápido)

Mientras el SEO orgánico madura durante las primeras semanas, usa el material ya generado en `marketing_assets/` para atraer visitas con intención de compra inmediata sin mostrar tu cara ni gastar un centavo:

1. **Pinterest SEO Visual (2 pines/día — tráfico pasivo duradero)**:
   - Crea una cuenta Business gratuita en Pinterest en inglés (*"MarginStack — Creator & SaaS Profit Tools"*).
   - Sube las 12 tarjetas de `marketing_assets/infographic_cards_svg/` (puedes convertirlas a PNG con cualquier visor o `rsvg-convert` / navegador) usando los títulos y enlaces exactos de `marketing_assets/30_day_social_calendar.md`.
2. **Reddit Value Posts (2 posts/semana — picos de 500 a 5,000 visitas)**:
   - Abre `marketing_assets/reddit_value_posts.md`. Cada post entrega el cálculo completo dentro del texto (cero spam) y deja el enlace interactivo al final para quien quiera probar sus propios números. Responde comentarios con amabilidad.
3. **YouTube Shorts / TikTok / Reels Faceless (3 videos/semana)**:
   - Abre `marketing_assets/faceless_shorts_scripts.md`.
   - Graba 25 segundos de la pantalla de tu navegador moviendo el *slider* de ingresos en tu calculadora, genera la voz en inglés gratis (CapCut TTS / Clipchamp / `edge-tts`) y pon el enlace de tu web en la biografía.

---

## 8. Cómo Escalar a +500 o +1,000 Páginas Cuando Quieras

El motor es 100% declarativo:
- Cada vez que agregues una plataforma nueva dentro de `data/platforms.json` y ejecutes `python3 build.py`, el sistema creará **automáticamente** su calculadora individual, todas sus páginas `X vs Y` contra cada competidor de su categoría, sus 4 páginas de escenarios por nivel de ingresos, actualizará las tablas comparativas, el `sitemap.xml` y el `llms.txt`.
- Cuando tengas un pequeño flujo de caja ($10 USD), compra un dominio `.com` limpio en Cloudflare Registrar (ej. `marginstackhq.com` o similar) y conéctalo en 2 clics a tu proyecto de Cloudflare Pages para multiplicar tu autoridad SEO.
