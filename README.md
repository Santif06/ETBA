# Torneo ETBA

Sitio estático del torneo. El contenido público se genera en `data/torneo.json`
a partir del Excel local y se publica en Vercel desde la raíz del proyecto.

## Actualizar fechas

1. Descargá el Excel actualizado y guardalo como
   `imports_local/ETBA MANAGEMENT.xlsx`.
2. Desde la raíz del proyecto, generá los datos y ejecutá las pruebas:

   ```powershell
   python scripts\build_torneo.py
   python -m unittest discover -s tests
   ```

3. Probá el sitio localmente:

   ```powershell
   python -m http.server 8000
   ```

   Abrí `http://localhost:8000` y revisá fixture, posiciones y equipos.
4. Confirmá los cambios, hacé `git push` a la rama conectada con Vercel y
   verificá el auto-deploy.
