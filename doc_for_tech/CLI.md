# LUCY 2.0 — CLI Reference

**Autor:** Carlos Dagorret  
**Fecha:** May/2026  
**Versión:** 2.0

## Entry Point

```bash
python src/cli/main.py [command] [subcommand] [options]
```

## Comandos

### person

Crear persona:

```bash
python src/cli/main.py person create \
  --dni 12345678 \
  --nombre "Juan García" \
  --email juan@unrc.edu.ar \
  --type student
```

Listar personas:

```bash
python src/cli/main.py person list --limit 10
```

Ver persona:

```bash
python src/cli/main.py person show --dni 12345678
```

### actions

```bash
python src/cli/main.py actions create_user_teams --person-id <uuid>
python src/cli/main.py actions create_user_moodle --person-id <uuid>
```

### batch

```bash
python src/cli/main.py batch provision_csv --file aspirantes.csv
```

### accounts

```bash
python src/cli/main.py accounts list --limit 20
```

### health

```bash
python src/cli/main.py health status
```

## Ejemplo operativo mínimo

```bash
python src/cli/main.py person create --dni 20123456 --nombre "María Gómez" --email maria@unrc.edu.ar --type student
python src/cli/main.py person list --limit 5
python src/cli/main.py health status
```

---

-- by Carlos May/2026
