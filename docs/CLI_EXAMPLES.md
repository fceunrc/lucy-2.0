---
File: docs/CLI_EXAMPLES.md
Description: Ejemplos prácticos copy-paste para CLI: flujo completo, errores, carga local, caso 1500 aspirantes y checklist operativo.
Date: Mayo 2026
Autor: Carlos Dagorret - MT³
---

# LUCY 2.0 - CLI Examples

## Antes de Empezar

Ejecutá estos comandos desde la raíz del proyecto:

```bash
cd ~/work/lucy2
source venv/bin/activate
podman-compose up -d
python manage.py migrate
python src/cli/main.py health status
```

Si `python` no está disponible en tu shell, usá:

```bash
venv/bin/python src/cli/main.py health status
```

---

## Caso 1: Crear una Persona Student

```bash
python src/cli/main.py person create \
  --dni 12345678 \
  --nombre "Juan García" \
  --email "juan@unrc.edu.ar" \
  --type student
```

Salida esperada:

```text
✓ Person created: 550e8400-e29b-41d4-a716-446655440000
```

Guardar el ID:

```bash
PERSON_ID=550e8400-e29b-41d4-a716-446655440000
```

Crear cuenta Teams:

```bash
python src/cli/main.py actions create_user_teams --person-id "$PERSON_ID"
```

Crear cuenta Moodle:

```bash
python src/cli/main.py actions create_user_moodle --person-id "$PERSON_ID"
```

---

## Caso 2: Crear Personas de Distintos Tipos

Student:

```bash
python src/cli/main.py person create \
  --dni 23456789 \
  --nombre "Lucía Torres" \
  --email "lucia.torres@unrc.edu.ar" \
  --type student
```

Postgraduate:

```bash
python src/cli/main.py person create \
  --dni 34567890 \
  --nombre "María López" \
  --email "maria.lopez@unrc.edu.ar" \
  --type postgraduate
```

Civilian:

```bash
python src/cli/main.py person create \
  --dni 45678901 \
  --nombre "Carlos Pérez" \
  --email "carlos.perez@unrc.edu.ar" \
  --type civilian
```

Verificar en Django:

```bash
python manage.py shell -c "from apps.persons.models import Person; print(list(Person.objects.values('dni', 'nombre', 'person_type', 'source')))"
```

---

## Caso 3: Listar y Consultar desde CLI

Listar personas:

```bash
python src/cli/main.py person list --limit 10
python src/cli/main.py person list --type student --status active
```

Consultar por DNI:

```bash
python src/cli/main.py person show --dni 12345678
```

Consultar cuentas:

```bash
python src/cli/main.py accounts list --service teams
python src/cli/main.py accounts list --person-id 550e8400-e29b-41d4-a716-446655440000
```

---

## Caso 4: Flujo Completo Copy-Paste

Este script crea una persona, recupera su ID desde la base de datos y crea cuentas en Teams y Moodle.

```bash
set -e

DNI=56789012
NOMBRE="Ana Martínez"
EMAIL="ana.martinez@unrc.edu.ar"
TYPE=student

python src/cli/main.py person create \
  --dni "$DNI" \
  --nombre "$NOMBRE" \
  --email "$EMAIL" \
  --type "$TYPE"

PERSON_ID=$(python manage.py shell -c "from apps.persons.models import Person; print(Person.objects.get(dni='$DNI').id)")

python src/cli/main.py actions create_user_teams --person-id "$PERSON_ID"
python src/cli/main.py actions create_user_moodle --person-id "$PERSON_ID"

python manage.py shell -c "from apps.user_accounts.models import UserAccount; print(list(UserAccount.objects.filter(person_id='$PERSON_ID').values('service', 'account_id', 'status')))"
```

Salida esperada:

```text
✓ Person created: 550e8400-e29b-41d4-a716-446655440000
✓ Teams account created: 56789012-teams
✓ Moodle account created: 56789012-moodle
[{'service': 'teams', 'account_id': '56789012-teams', 'status': 'active'}, {'service': 'moodle', 'account_id': '56789012-moodle', 'status': 'active'}]
```

---

## Caso 5: Health Check Operativo

```bash
python src/cli/main.py health status
```

Salida OK:

```text
Service     Status  Details
----------  ------  ---------------
PostgreSQL  ✓ OK    Connected
Redis       ✓ OK    Ping successful
Celery      ✓ OK    App loaded
```

Salida con Redis apagado:

```text
Service     Status  Details
----------  ------  -------------------------------------------------------
PostgreSQL  ✓ OK    Connected
Redis       ✗ FAIL  Error 111 connecting to localhost:6379. Connection refused.
Celery      ✓ OK    App loaded
```

Levantar Redis:

```bash
podman-compose up -d redis
python src/cli/main.py health status
```

---

## Caso 6: Errores Frecuentes

DNI duplicado:

```bash
python src/cli/main.py person create \
  --dni 12345678 \
  --nombre "Juan García" \
  --email "juan.otra@unrc.edu.ar" \
  --type student
```

Salida:

```text
Error: DNI ya existe: 12345678
```

DNI inválido:

```bash
python src/cli/main.py person create \
  --dni abc \
  --nombre "Persona Test" \
  --email "persona.test@unrc.edu.ar" \
  --type student
```

Salida:

```text
Error: DNI must contain 7 to 9 digits
```

Email inválido:

```bash
python src/cli/main.py person create \
  --dni 67890123 \
  --nombre "Persona Test" \
  --email "sin-arroba" \
  --type student
```

Salida:

```text
Error: email_personal: Enter a valid email address.
```

Persona inexistente:

```bash
python src/cli/main.py actions create_user_teams \
  --person-id 550e8400-e29b-41d4-a716-446655440000
```

Salida:

```text
Error: Person no existe: 550e8400-e29b-41d4-a716-446655440000
```

---

## Caso 7: Carga Local de 10 Aspirantes

Este ejemplo usa la CLI en un loop y sirve para probar el flujo antes de correr cargas grandes.

```bash
set -e

for i in $(seq 1 10); do
  DNI=$((70000000 + i))
  NOMBRE="Aspirante $i"
  EMAIL="aspirante${i}@unrc.edu.ar"

  python src/cli/main.py person create \
    --dni "$DNI" \
    --nombre "$NOMBRE" \
    --email "$EMAIL" \
    --type student

  PERSON_ID=$(python manage.py shell -c "from apps.persons.models import Person; print(Person.objects.get(dni='$DNI').id)")

  python src/cli/main.py actions create_user_teams --person-id "$PERSON_ID"
  python src/cli/main.py actions create_user_moodle --person-id "$PERSON_ID"
done
```

Verificar conteo:

```bash
python manage.py shell -c "from apps.persons.models import Person; print(Person.objects.filter(dni__gte='70000001', dni__lte='70000010').count())"
python manage.py shell -c "from apps.user_accounts.models import UserAccount; print(UserAccount.objects.filter(person__dni__gte='70000001', person__dni__lte='70000010').count())"
```

Salida esperada:

```text
10
20
```

Limpiar datos de esta prueba:

```bash
python manage.py shell -c "from apps.persons.models import Person; Person.objects.filter(dni__gte='70000001', dni__lte='70000010').delete()"
```

---

## Caso 8: 1500 Aspirantes

Para 1500 aspirantes, no conviene pegar 1500 comandos manualmente. Usá un CSV y un script controlado.

Formato `aspirantes.csv`:

```csv
dni,nombre,email,type
71000001,Aspirante 1,aspirante1@unrc.edu.ar,student
71000002,Aspirante 2,aspirante2@unrc.edu.ar,student
71000003,Aspirante 3,aspirante3@unrc.edu.ar,student
```

Script `scripts/provision_aspirantes_cli.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail

CSV_FILE="${1:-aspirantes.csv}"
LOG_FILE="${2:-provision_aspirantes_cli.log}"

echo "started_at=$(date --iso-8601=seconds)" | tee "$LOG_FILE"

tail -n +2 "$CSV_FILE" | while IFS=, read -r DNI NOMBRE EMAIL TYPE; do
  echo "person.create dni=$DNI email=$EMAIL type=$TYPE" | tee -a "$LOG_FILE"

  if ! python src/cli/main.py person create \
    --dni "$DNI" \
    --nombre "$NOMBRE" \
    --email "$EMAIL" \
    --type "$TYPE" >>"$LOG_FILE" 2>&1; then
    echo "failed person.create dni=$DNI" | tee -a "$LOG_FILE"
    continue
  fi

  PERSON_ID=$(python manage.py shell -c "from apps.persons.models import Person; print(Person.objects.get(dni='$DNI').id)")

  echo "teams.create person_id=$PERSON_ID" | tee -a "$LOG_FILE"
  python src/cli/main.py actions create_user_teams \
    --person-id "$PERSON_ID" >>"$LOG_FILE" 2>&1 || echo "failed teams dni=$DNI" | tee -a "$LOG_FILE"

  echo "moodle.create person_id=$PERSON_ID" | tee -a "$LOG_FILE"
  python src/cli/main.py actions create_user_moodle \
    --person-id "$PERSON_ID" >>"$LOG_FILE" 2>&1 || echo "failed moodle dni=$DNI" | tee -a "$LOG_FILE"
done

echo "finished_at=$(date --iso-8601=seconds)" | tee -a "$LOG_FILE"
```

Ejecutar:

```bash
chmod +x scripts/provision_aspirantes_cli.sh
scripts/provision_aspirantes_cli.sh aspirantes.csv provision_aspirantes_cli.log
```

Verificar totales:

```bash
python manage.py shell -c "from apps.persons.models import Person; print(Person.objects.filter(dni__gte='71000001', dni__lte='71001500').count())"
python manage.py shell -c "from apps.user_accounts.models import UserAccount; print(UserAccount.objects.filter(person__dni__gte='71000001', person__dni__lte='71001500', service='teams').count())"
python manage.py shell -c "from apps.user_accounts.models import UserAccount; print(UserAccount.objects.filter(person__dni__gte='71000001', person__dni__lte='71001500', service='moodle').count())"
```

Performance esperado en entorno local con servicios mockeables:

| Volumen | Operaciones | Tiempo esperado |
|---------|-------------|-----------------|
| 10 aspirantes | 10 personas + 20 cuentas | Menos de 1 minuto |
| 100 aspirantes | 100 personas + 200 cuentas | 2 a 5 minutos |
| 1500 aspirantes | 1500 personas + 3000 cuentas | 30 a 90 minutos |

Factores que afectan la duración:

- Latencia de PostgreSQL.
- Logs en disco.
- Uso de `manage.py shell` por cada fila.
- Servicios reales de Teams y Moodle cuando se conecten APIs externas.
- CPU disponible para Python y contenedores.

Para cargas reales de 1500 aspirantes, preferí Celery o un comando batch dedicado si se necesita throughput alto. La CLI actual es útil para operación controlada, scripts pequeños y diagnóstico.

---

## Caso 9: CSV con Comando Batch

Crear `aspirantes.csv`:

```csv
dni,nombre,email,type
72000001,Aspirante Batch 1,batch1@unrc.edu.ar,student
72000002,Aspirante Batch 2,batch2@unrc.edu.ar,student
```

Procesar todo:

```bash
python src/cli/main.py batch provision_csv --file aspirantes.csv
```

Procesar solo personas y Moodle:

```bash
python src/cli/main.py batch provision_csv --file aspirantes.csv --skip-teams
```

Procesar solo personas:

```bash
python src/cli/main.py batch provision_csv \
  --file aspirantes.csv \
  --skip-teams \
  --skip-moodle
```

---

## Caso 10: CSV con Menos Overhead

Este script evita llamar `manage.py shell` por cada fila para recuperar IDs. Usa un bloque Python para leer personas creadas y luego llama la CLI para acciones.

```bash
set -euo pipefail

CSV_FILE=aspirantes.csv

tail -n +2 "$CSV_FILE" | while IFS=, read -r DNI NOMBRE EMAIL TYPE; do
  python src/cli/main.py person create \
    --dni "$DNI" \
    --nombre "$NOMBRE" \
    --email "$EMAIL" \
    --type "$TYPE" || true
done

python manage.py shell -c "
from apps.persons.models import Person
for person in Person.objects.filter(dni__gte='71000001', dni__lte='71001500').order_by('dni'):
    print(person.dni, person.id)
" > person_ids.txt

while read -r DNI PERSON_ID; do
  python src/cli/main.py actions create_user_teams --person-id "$PERSON_ID" || true
  python src/cli/main.py actions create_user_moodle --person-id "$PERSON_ID" || true
done < person_ids.txt
```

---

## Caso 11: Validar Estado de una Persona

Consultar persona por DNI:

```bash
python manage.py shell -c "from apps.persons.models import Person; p=Person.objects.get(dni='12345678'); print(p.id, p.dni, p.nombre, p.email_personal, p.person_type, p.source)"
```

Consultar cuentas:

```bash
python manage.py shell -c "from apps.user_accounts.models import UserAccount; print(list(UserAccount.objects.filter(person__dni='12345678').values('service', 'account_id', 'status')))"
```

Salida esperada:

```text
[{'service': 'teams', 'account_id': '12345678-teams', 'status': 'active'}, {'service': 'moodle', 'account_id': '12345678-moodle', 'status': 'active'}]
```

---

## Caso 12: Reset Local Completo

Usar solamente en entorno local.

```bash
podman-compose down -v
podman-compose up -d
sleep 10
python manage.py migrate
python src/cli/main.py health status
```

Si usás Docker:

```bash
docker-compose down -v
docker-compose up -d
sleep 10
python manage.py migrate
python src/cli/main.py health status
```

---

## Checklist de Operación

Antes de provisionar:

```bash
source venv/bin/activate
python manage.py check
python src/cli/main.py health status
```

Durante la carga:

```bash
tail -f provision_aspirantes_cli.log
podman ps
```

Después de la carga:

```bash
python manage.py shell -c "from apps.persons.models import Person; print(Person.objects.count())"
python manage.py shell -c "from apps.user_accounts.models import UserAccount; print(UserAccount.objects.count())"
python src/cli/main.py health status
```

---

## Referencias

- [CLI Reference](CLI.md)
- [Project README](../README.md)
- `src/cli/main.py`
- `src/cli/commands/person.py`
- `src/cli/commands/actions.py`
- `src/cli/commands/health.py`
- `src/cli/outputs.py`
