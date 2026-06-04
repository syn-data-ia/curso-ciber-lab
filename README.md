# Plataforma de Ciberseguridad — Full-stack (Next.js + FastAPI)

Arquitectura de dos servicios para probar Next.js (frontend) + FastAPI (backend) juntos.
Corresponde a la **Fase 1** de `12-despliegue-digitalocean.md`.

```
Navegador
   │
   ▼
Frontend  (Next.js, :3000)   ← sirve la UI; proxya /api/* al backend
   │  BACKEND_URL=http://backend:8000
   ▼
Backend   (FastAPI, :8000)   ← contenido, tutor IA, evaluación, lógica
   │  DATABASE_URL
   ▼
PostgreSQL (:5432)           ← usuarios, entregas, progreso
```

El frontend **no tiene lógica de negocio**: solo UI + un proxy. Toda la lógica
(contenido de módulos, tutor IA, evaluación, base de datos) vive en el backend Python.

## Probarlo (lo más fácil): docker-compose

```bash
docker compose up --build
# abre http://localhost:3000
```

Levanta los tres servicios. Sin `AI_API_KEY`, el tutor y la evaluación van en modo
stub (sin coste). Para respuestas reales, añade la clave en `docker-compose.yml`
(servicio `backend`, variable `AI_API_KEY`).

## Probarlo sin docker (dos terminales)

Terminal 1 — backend:
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```

Terminal 2 — frontend:
```bash
cd frontend
npm install
BACKEND_URL=http://localhost:8000 npm run dev
# abre http://localhost:3000
```

## Estructura

```
fullstack/
├── docker-compose.yml      # orquesta backend + frontend + postgres
├── backend/                # FastAPI (API pura)
│   ├── app/                # main, routers, ai_client, database, content_loader
│   ├── content/            # módulos en .md (A1, F-IA1)
│   ├── requirements.txt
│   └── Dockerfile
└── frontend/               # Next.js (UI + proxy)
    ├── app/
    │   ├── page.tsx        # interfaz
    │   └── api/[...path]/   # proxy catch-all al backend
    ├── package.json
    └── Dockerfile
```

## Probado de extremo a extremo

Integración verificada: el navegador llama al frontend, que proxya al backend,
que sirve contenido, ejecuta tutor y evaluación, y persiste en PostgreSQL
(submission_id incrementa correctamente). El 404 se propaga bien por el proxy.

## Desplegar en DigitalOcean App Platform

Dos servicios en una misma App, enrutados por path:
- **backend** → ruta `/api`, health `/api/health`, con el secreto `AI_API_KEY`.
- **frontend** → ruta `/`, con `BACKEND_URL` apuntando al servicio backend.
- **PostgreSQL** gestionado, vinculado al backend (inyecta `DATABASE_URL`).

App Platform enruta `/api/*` al backend y `/` al frontend, mismo origen, sin CORS.

## Notas de diseño

- Las llamadas a la IA y a la BD ocurren **solo en el backend**, nunca en el navegador
  (la clave y las credenciales no se exponen) — lección del propio módulo A1.
- Añadir un módulo = soltar su `.md` en `backend/content/`.
- Versión de Next.js: revisar avisos de seguridad y actualizar a un parche reciente
  antes de producción.
