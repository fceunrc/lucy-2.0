# LUCY 2.0 - MULTI-PROVEEDOR ARCHITECTURE

**Status:** Design Specification  
**Date:** May 2026  
**Author:** Carlos

---

## 1. OVERVIEW

Lucy 2.0 usa **Provider Pattern** para soportar múltiples proveedores de email/classroom:

- **Teams** (con licencia) para alumnos reales
- **Google Workspace** (sin licencia) para postgrado/extensión
- **Moodle** (solo classroom, no cambia)

**Admin configura qué proveedor usar por tipo de alumno, SIN código.**

---

## 2. ESTRUCTURA DE CARPETAS

```
lucy-2.0/
├── cli/
│   ├── teams/
│   │   ├── __init__.py
│   │   ├── crear.py              # Teams: crear cuenta
│   │   ├── borrar.py             # Teams: borrar cuenta
│   │   ├── asignar_licencia.py   # Teams: asignar licencia
│   │   └── suspender.py          # Teams: suspender
│   │
│   ├── google/
│   │   ├── __init__.py
│   │   ├── crear.py              # Google: crear cuenta
│   │   ├── borrar.py             # Google: borrar
│   │   └── suspender.py          # Google: suspender
│   │
│   ├── moodle/
│   │   ├── __init__.py
│   │   ├── enrolar.py            # Enrolar en curso
│   │   ├── suspender.py          # Suspender enrolamiento
│   │   └── unenrolar.py          # Desenrolar
│   │
│   ├── alumnos/
│   │   ├── __init__.py
│   │   ├── crear.py              # ← DECIDE: Teams o Google
│   │   ├── borrar.py             # ← Según config
│   │   └── suspender.py          # ← Multi-proveedor
│   │
│   └── __init__.py
│
├── services/
│   ├── providers/
│   │   ├── __init__.py
│   │   ├── base_provider.py      # Interfaz abstracta
│   │   ├── teams_provider.py     # Implementación Teams
│   │   ├── google_provider.py    # Implementación Google
│   │   └── provider_factory.py   # Factory para instanciar
│   │
│   ├── __init__.py
│   ├── teams_service.py          # Wrapper Teams API
│   ├── google_service.py         # Wrapper Google API
│   ├── moodle_service.py         # Wrapper Moodle API
│   ├── sial_service.py           # Wrapper SIAL API
│   └── email_service.py          # Envío de emails
│
├── models/
│   ├── __init__.py
│   ├── estudiante.py             # Student model
│   ├── profesor.py               # Professor model
│   ├── postgrado.py              # Postgrado model
│   └── audit_log.py              # Audit log model
│
├── config/
│   ├── __init__.py
│   ├── settings.py               # Config global (Teams vs Google)
│   └── providers_config.py       # Config por tipo alumno
│
├── jobs/
│   ├── __init__.py
│   ├── process_student_job.py    # Job: procesar alumno
│   ├── sync_sial_job.py          # Job: sincronizar SIAL
│   └── lifecycle_job.py          # Job: lifecycle check
│
├── tests/
│   ├── __init__.py
│   ├── test_teams_provider.py
│   ├── test_google_provider.py
│   ├── test_alumnos_cli.py
│   └── test_models.py
│
├── main.py                       # FastAPI app
├── celery_app.py                 # Celery config
├── requirements.txt
├── .env.example
├── docker-compose.yml
├── Dockerfile
└── README.md
```

---

## 3. CONFIGURACIÓN (config/settings.py)

```python
# config/settings.py

from enum import Enum

class StudentType(str, Enum):
    ALUMNO_REAL = "alumno_real"
    POSTGRADO = "postgrado"
    EXTENSION = "extension"

# ============================================
# PROVIDERS: ¿Quién maneja el email/classroom?
# ============================================

ACTIVE_PROVIDERS = {
    "email": "teams",          # "teams" o "google"
    "classroom": "moodle",     # Siempre Moodle (no cambia)
}

# ============================================
# CONFIG POR TIPO DE ALUMNO
# ============================================

STUDENT_TYPE_CONFIG = {
    StudentType.ALUMNO_REAL: {
        "email_provider": "teams",
        "needs_license": True,
        "description": "Alumno de la Facultad",
    },
    StudentType.POSTGRADO: {
        "email_provider": "google",
        "needs_license": False,
        "description": "Alumno de postgrado (fuente: formulario)",
    },
    StudentType.EXTENSION: {
        "email_provider": "google",
        "needs_license": False,
        "description": "Curso de extensión (fuente: formulario)",
    },
}

# ============================================
# TEAMS CONFIG
# ============================================

TEAMS_TENANT_ID = "your-tenant-id"
TEAMS_CLIENT_ID = "your-client-id"
TEAMS_CLIENT_SECRET = "your-client-secret"
TEAMS_GRAPH_API = "https://graph.microsoft.com/v1.0"

# ============================================
# GOOGLE CONFIG
# ============================================

GOOGLE_SERVICE_ACCOUNT_FILE = "/path/to/service-account.json"
GOOGLE_DOMAIN = "unrc.edu.ar"
GOOGLE_ADMIN_USER = "admin@unrc.edu.ar"

# ============================================
# MOODLE CONFIG
# ============================================

MOODLE_URL = "https://moodle.unrc.edu.ar"
MOODLE_TOKEN = "your-moodle-token"

# ============================================
# SIAL CONFIG
# ============================================

SIAL_API_URL = "https://sial.unrc.edu.ar/api"
SIAL_API_KEY = "your-sial-api-key"

# ============================================
# DATABASE
# ============================================

DATABASE_URL = "postgresql://lucy:password@localhost/lucy_db"

# ============================================
# REDIS / CELERY
# ============================================

REDIS_URL = "redis://localhost:6379/0"
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL

# ============================================
# AUDIT LOG
# ============================================

AUDIT_LOG_ENABLED = True
AUDIT_LOG_RETENTION_DAYS = 90
```

---

## 4. INTERFAZ BASE (Base Provider)

```python
# services/providers/base_provider.py

from abc import ABC, abstractmethod
from models.estudiante import Estudiante
from typing import Dict, Any

class BaseEmailProvider(ABC):
    """
    Interfaz abstracta para proveedores de email.
    Teams y Google deben implementar estos métodos.
    """
    
    @abstractmethod
    def create_account(self, estudiante: Estudiante) -> Dict[str, Any]:
        """
        Crear cuenta de email.
        
        Args:
            estudiante: Estudiante model
            
        Returns:
            {
                'success': bool,
                'user_id': str (si success=True),
                'email': str (si success=True),
                'error': str (si success=False),
            }
        """
        pass
    
    @abstractmethod
    def delete_account(self, user_id: str) -> Dict[str, Any]:
        """
        Borrar cuenta de email.
        
        Returns:
            {'success': bool, 'error': str}
        """
        pass
    
    @abstractmethod
    def suspend_account(self, user_id: str) -> Dict[str, Any]:
        """
        Suspender cuenta (sin borrar).
        
        Returns:
            {'success': bool, 'error': str}
        """
        pass
    
    @abstractmethod
    def reset_password(self, user_id: str) -> Dict[str, Any]:
        """
        Resetear contraseña.
        
        Returns:
            {'success': bool, 'temp_password': str, 'error': str}
        """
        pass
```

---

## 5. IMPLEMENTACIÓN: TEAMS PROVIDER

```python
# services/providers/teams_provider.py

from base_provider import BaseEmailProvider
from services.teams_service import TeamsService
from models.estudiante import Estudiante
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class TeamsProvider(BaseEmailProvider):
    """Implementación de Teams como proveedor de email."""
    
    def __init__(self):
        self.teams = TeamsService()
    
    def create_account(self, estudiante: Estudiante) -> Dict[str, Any]:
        """
        Crear cuenta en Teams + asignar licencia.
        """
        try:
            # Paso 1: Crear usuario en Azure AD
            user_result = self.teams.create_user(estudiante)
            if not user_result['success']:
                logger.error(f"Teams create_user failed: {user_result['error']}")
                return user_result
            
            user_id = user_result['user_id']
            email = user_result['email']
            
            # Paso 2: Asignar licencia
            license_result = self.teams.assign_license(user_id)
            if not license_result['success']:
                logger.warning(f"Teams assign_license failed: {license_result['error']}")
                # No es crítico, pero registramos
            
            return {
                'success': True,
                'user_id': user_id,
                'email': email,
                'license_assigned': license_result['success'],
            }
        
        except Exception as e:
            logger.exception(f"Teams create_account exception: {e}")
            return {'success': False, 'error': str(e)}
    
    def delete_account(self, user_id: str) -> Dict[str, Any]:
        """Borrar usuario de Teams."""
        try:
            return self.teams.delete_user(user_id)
        except Exception as e:
            logger.exception(f"Teams delete_account exception: {e}")
            return {'success': False, 'error': str(e)}
    
    def suspend_account(self, user_id: str) -> Dict[str, Any]:
        """Suspender usuario (deshabilitar)."""
        try:
            return self.teams.disable_user(user_id)
        except Exception as e:
            logger.exception(f"Teams suspend_account exception: {e}")
            return {'success': False, 'error': str(e)}
    
    def reset_password(self, user_id: str) -> Dict[str, Any]:
        """Resetear contraseña."""
        try:
            return self.teams.reset_password(user_id)
        except Exception as e:
            logger.exception(f"Teams reset_password exception: {e}")
            return {'success': False, 'error': str(e)}
```

---

## 6. IMPLEMENTACIÓN: GOOGLE PROVIDER

```python
# services/providers/google_provider.py

from base_provider import BaseEmailProvider
from services.google_service import GoogleService
from models.estudiante import Estudiante
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class GoogleProvider(BaseEmailProvider):
    """Implementación de Google Workspace como proveedor de email."""
    
    def __init__(self):
        self.google = GoogleService()
    
    def create_account(self, estudiante: Estudiante) -> Dict[str, Any]:
        """
        Crear cuenta en Google Workspace (sin licencia automática).
        """
        try:
            # Crear usuario
            result = self.google.create_user(estudiante)
            if not result['success']:
                logger.error(f"Google create_user failed: {result['error']}")
                return result
            
            return {
                'success': True,
                'user_id': result['user_id'],
                'email': result['email'],
                'license_assigned': False,  # Google no asigna licencia automática
            }
        
        except Exception as e:
            logger.exception(f"Google create_account exception: {e}")
            return {'success': False, 'error': str(e)}
    
    def delete_account(self, user_id: str) -> Dict[str, Any]:
        """Borrar usuario de Google."""
        try:
            return self.google.delete_user(user_id)
        except Exception as e:
            logger.exception(f"Google delete_account exception: {e}")
            return {'success': False, 'error': str(e)}
    
    def suspend_account(self, user_id: str) -> Dict[str, Any]:
        """Suspender usuario (deshabilitar)."""
        try:
            return self.google.disable_user(user_id)
        except Exception as e:
            logger.exception(f"Google suspend_account exception: {e}")
            return {'success': False, 'error': str(e)}
    
    def reset_password(self, user_id: str) -> Dict[str, Any]:
        """Resetear contraseña."""
        try:
            return self.google.reset_password(user_id)
        except Exception as e:
            logger.exception(f"Google reset_password exception: {e}")
            return {'success': False, 'error': str(e)}
```

---

## 7. FACTORY (Provider Factory)

```python
# services/providers/provider_factory.py

from config.settings import STUDENT_TYPE_CONFIG
from .teams_provider import TeamsProvider
from .google_provider import GoogleProvider
from typing import Union

def get_provider(student_type: str) -> Union[TeamsProvider, GoogleProvider]:
    """
    Factory: retorna el provider correcto según tipo de alumno.
    
    Args:
        student_type: "alumno_real" | "postgrado" | "extension"
    
    Returns:
        Instancia de TeamsProvider o GoogleProvider
    
    Raises:
        ValueError: si el tipo no existe
    """
    
    if student_type not in STUDENT_TYPE_CONFIG:
        raise ValueError(f"Unknown student type: {student_type}")
    
    config = STUDENT_TYPE_CONFIG[student_type]
    provider_name = config.get("email_provider")
    
    if provider_name == "teams":
        return TeamsProvider()
    elif provider_name == "google":
        return GoogleProvider()
    else:
        raise ValueError(f"Unknown provider: {provider_name}")


def get_provider_name(student_type: str) -> str:
    """Obtener nombre del provider (string)."""
    if student_type not in STUDENT_TYPE_CONFIG:
        raise ValueError(f"Unknown student type: {student_type}")
    return STUDENT_TYPE_CONFIG[student_type].get("email_provider")
```

---

## 8. CLI: ALUMNOS (Multi-Proveedor)

```python
# cli/alumnos/crear.py

import sys
import logging
from services.providers.provider_factory import get_provider, get_provider_name
from models.estudiante import Estudiante
from config.settings import StudentType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """
    Crear alumno en el proveedor que corresponda.
    
    Usage:
        python cli/alumnos/crear.py a12345678 "Juan García" alumno_real
        python cli/alumnos/crear.py a87654321 "María López" postgrado
    """
    
    if len(sys.argv) < 4:
        print("Usage: python cli/alumnos/crear.py <dni> <nombre> <tipo>")
        print("  tipo: alumno_real | postgrado | extension")
        sys.exit(1)
    
    dni = sys.argv[1]
    nombre = sys.argv[2]
    student_type = sys.argv[3]
    
    try:
        # Validar tipo
        if student_type not in [e.value for e in StudentType]:
            print(f"Error: tipo debe ser: alumno_real | postgrado | extension")
            sys.exit(1)
        
        # Crear modelo
        est = Estudiante(dni=dni, nombre=nombre, tipo=student_type)
        logger.info(f"Creating student: {dni} ({nombre}) - Type: {student_type}")
        
        # Obtener provider AUTOMÁTICAMENTE según config
        provider = get_provider(student_type)
        provider_name = get_provider_name(student_type)
        logger.info(f"Using provider: {provider_name}")
        
        # Crear en el proveedor
        resultado = provider.create_account(est)
        
        if resultado['success']:
            print(f"✓ Alumno creado exitosamente")
            print(f"  DNI: {dni}")
            print(f"  Nombre: {nombre}")
            print(f"  Tipo: {student_type}")
            print(f"  Proveedor: {provider_name}")
            print(f"  User ID: {resultado['user_id']}")
            print(f"  Email: {resultado['email']}")
            if 'license_assigned' in resultado:
                print(f"  Licencia asignada: {resultado['license_assigned']}")
            sys.exit(0)
        else:
            print(f"✗ Error al crear alumno")
            print(f"  Error: {resultado['error']}")
            logger.error(f"create_account failed: {resultado['error']}")
            sys.exit(1)
    
    except ValueError as e:
        print(f"✗ Error de configuración: {e}")
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    
    except Exception as e:
        print(f"✗ Error inesperado: {e}")
        logger.exception(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

---

## 9. CLI DIRECTO: TEAMS / GOOGLE (Bajo nivel)

### Crear directamente en Teams:

```python
# cli/teams/crear.py

import sys
from services.teams_service import TeamsService
from models.estudiante import Estudiante

def main():
    """
    Crear usuario DIRECTAMENTE en Teams.
    
    Usage:
        python cli/teams/crear.py a12345678 "Juan García" juan@unrc.edu.ar
    """
    
    dni = sys.argv[1]
    nombre = sys.argv[2]
    email = sys.argv[3]
    
    est = Estudiante(dni=dni, nombre=nombre, email=email)
    teams = TeamsService()
    resultado = teams.create_user(est)
    
    if resultado['success']:
        print(f"✓ Creado en Teams: {resultado['user_id']}")
        sys.exit(0)
    else:
        print(f"✗ Error: {resultado['error']}")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

### Crear directamente en Google:

```python
# cli/google/crear.py

import sys
from services.google_service import GoogleService
from models.estudiante import Estudiante

def main():
    """
    Crear usuario DIRECTAMENTE en Google Workspace.
    
    Usage:
        python cli/google/crear.py a12345678 "Juan García"
    """
    
    dni = sys.argv[1]
    nombre = sys.argv[2]
    
    est = Estudiante(dni=dni, nombre=nombre)
    google = GoogleService()
    resultado = google.create_user(est)
    
    if resultado['success']:
        print(f"✓ Creado en Google: {resultado['user_id']}")
        sys.exit(0)
    else:
        print(f"✗ Error: {resultado['error']}")
        sys.exit(1)

if __name__ == '__main__':
    main()
```

---

## 10. FLUJO COMPLETO: Crear Alumno

```
Admin crea alumno con tipo "postgrado"
    ↓
CLI: python cli/alumnos/crear.py a87654321 "María López" postgrado
    ↓
get_provider("postgrado")
    ↓
Lee config: postgrado → "google"
    ↓
Instancia GoogleProvider()
    ↓
GoogleProvider.create_account(estudiante)
    ↓
Google Workspace: crea usuario maria.lopez@unrc.edu.ar
    ↓
Retorna: {success: True, user_id: "...", email: "..."}
    ↓
CLI muestra: "✓ Alumno creado en Google"
    ↓
Auditoría registra: "Alumno a87654321 creado en Google via CLI"
```

---

## 11. ¿CÓMO CAMBIA DE TEAMS A GOOGLE?

**Opción A: Cambiar globalmente (todo el mundo pasa a Google)**

```python
# config/settings.py
ACTIVE_PROVIDERS = {
    "email": "google",  # ← Cambiar de "teams" a "google"
}
```

**Opción B: Cambiar por tipo de alumno**

```python
# config/settings.py
STUDENT_TYPE_CONFIG = {
    StudentType.ALUMNO_REAL: {
        "email_provider": "google",  # ← Cambiar de "teams" a "google"
        "needs_license": False,
    },
    ...
}
```

**Opción C: Dinámico en admin dashboard**

Admin configura desde web, Lucy lee de DB, sin tocar código.

---

## 12. TESTING

```python
# tests/test_alumnos_cli.py

import pytest
from cli.alumnos.crear import main
from services.providers.provider_factory import get_provider
from config.settings import StudentType

def test_create_alumno_real_uses_teams():
    """Alumno real debe usar Teams."""
    provider = get_provider(StudentType.ALUMNO_REAL.value)
    assert provider.__class__.__name__ == "TeamsProvider"

def test_create_postgrado_uses_google():
    """Postgrado debe usar Google."""
    provider = get_provider(StudentType.POSTGRADO.value)
    assert provider.__class__.__name__ == "GoogleProvider"

def test_cli_create_alumno():
    """Test CLI: crear alumno."""
    # Mock SIAL, Teams, etc.
    # Ejecutar CLI
    # Verificar resultado
    pass
```

---

## 13. VENTAJAS DE ESTE DISEÑO

✅ **Multi-proveedor:** Cambia de Teams a Google sin código  
✅ **Atómico:** Cada CLI hace UNA cosa  
✅ **Testeable:** Cada provider se testa independientemente  
✅ **Auditable:** Registra qué proveedor se usó  
✅ **Flexible:** Puedes agregar otro proveedor (Office365, etc.)  
✅ **No acoplado:** Si cambias Teams API, solo toquetás teams_service.py  

---

**Created:** May 2026  
**Next:** Sprint 1 implementation
