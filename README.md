# Taller 2: CRUD Python Django con MySQL Workbench

**Programa:** ADSO  
**Competencia:** Construcción del software  
**R.A:** Planear actividades de construcción del software de acuerdo con el diseño establecido  
**Instructor:** Jairo Augusto Arboleda Londoño (PMP®)  
**Fecha:** Marzo 23 de 2026  

---

## Descripción

Sistema CRUD web desarrollado en Python Django que permite gestionar pedidos de manera sencilla. El sistema administra **Clientes**, **Productos** y **Pedidos**, con una tabla intermedia de **DetallePedido** para manejar la relación muchos a muchos entre pedidos y productos.

---

## Tecnologías utilizadas

- **Backend:** Python 3.x + Django 4.1
- **Base de datos:** MySQL 8.x (MySQL Workbench)
- **Frontend:** Bootstrap 5.3.2 + Bootstrap Icons + SweetAlert2
- **Exportación:** fpdf2 (PDF) + openpyxl (Excel)

---

## Modelos (Tablas)

| Tabla | Campos |
|-------|--------|
| **Cliente** | id (PK), nombre, correo, direccion, telefono |
| **Producto** | id (PK), nombre, precio, stock |
| **Pedido** | id (PK), cliente_id (FK), fecha, estado |
| **DetallePedido** | id (PK), pedido_id (FK), producto_id (FK), cantidad, subtotal |

### Relaciones
- Un **Cliente** puede tener muchos **Pedidos** (1:N)
- Un **Pedido** pertenece a un solo **Cliente**
- Un **Pedido** tiene muchos **Productos** a través de **DetallePedido** (N:M)
- Un **Producto** puede estar en muchos pedidos

---

## Instalación del entorno

### 1. Requisitos previos

- Python 3.10 o superior: https://www.python.org/downloads/
- MySQL Workbench: https://dev.mysql.com/downloads/workbench/
- Git: https://git-scm.com/downloads

### 2. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/crud-pedidos-django.git
cd crud-pedidos-django
```

### 3. Crear y activar entorno virtual

```bash
# Crear entorno virtual
python -m venv .venv

# Activar en Windows
.venv\Scripts\activate

# Activar en Linux/Mac
source .venv/bin/activate
```

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

## Configuración de la base de datos MySQL

### 1. Crear la base de datos en MySQL Workbench

Abrir MySQL Workbench y ejecutar:

```sql
CREATE DATABASE crud_pedidos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. Verificar configuración en settings.py

El archivo `myproject/settings.py` ya está configurado con:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'crud_pedidos',
        'USER': 'root',
        'PASSWORD': '1234',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}
```

> Si tu usuario o contraseña de MySQL es diferente, actualiza los valores `USER` y `PASSWORD`.

---

## Creación del proyecto (pasos seguidos)

```bash
# 1. Instalar Django
pip install django

# 2. Crear proyecto
django-admin startproject myproject

# 3. Crear aplicación
cd myproject
python manage.py startapp gestion

# 4. Registrar la app en settings.py
# Agregar 'gestion' a INSTALLED_APPS
```

---

## Modelos

Los modelos se definen en `gestion/models.py`:

```python
class Cliente(models.Model):
    nombre = models.CharField(max_length=150)
    correo = models.EmailField(unique=True)
    direccion = models.TextField()
    telefono = models.CharField(max_length=20)

class Producto(models.Model):
    nombre = models.CharField(max_length=200)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)

class Pedido(models.Model):
    ESTADOS = [('Pendiente','Pendiente'),('Enviado','Enviado'),('Entregado','Entregado')]
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT)
    fecha = models.DateField()
    estado = models.CharField(max_length=10, choices=ESTADOS)

class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        # Subtotal calculado automáticamente
        self.subtotal = self.cantidad * self.producto.precio
        super().save(*args, **kwargs)
```

---

## Migraciones

```bash
# Crear archivos de migración
python manage.py makemigrations

# Aplicar migraciones a la base de datos MySQL
python manage.py migrate

# Verificar tablas creadas en MySQL Workbench:
# crud_pedidos > Tables: gestion_cliente, gestion_producto, gestion_pedido, gestion_detallepedido
```

---

## Vistas (CRUD)

Las vistas se encuentran en `gestion/views.py`. Se implementaron las siguientes operaciones para cada entidad:

| Entidad | Crear | Listar | Actualizar | Eliminar | Detalle |
|---------|-------|--------|------------|----------|---------|
| Cliente | ✅ | ✅ | ✅ | ✅ | ✅ |
| Producto | ✅ | ✅ | ✅ | ✅ | - |
| Pedido | ✅ | ✅ | ✅ | ✅ | ✅ |
| DetallePedido | ✅ (desde detalle pedido) | - | - | ✅ | - |

Todas las vistas requieren autenticación (`@login_required`).

---

## Templates

Los templates HTML se ubican en `templates/gestion/`:

| Archivo | Descripción |
|---------|-------------|
| `base.html` | Plantilla base con sidebar y Bootstrap 5 |
| `dashboard.html` | Panel principal con estadísticas |
| `cliente_list.html` | Listado de clientes con búsqueda y paginación |
| `cliente_form.html` | Formulario crear/editar cliente |
| `cliente_detail.html` | Detalle de cliente con sus pedidos |
| `producto_list.html` | Listado de productos con búsqueda y paginación |
| `producto_form.html` | Formulario crear/editar producto |
| `pedido_list.html` | Listado de pedidos con filtro de estado y paginación |
| `pedido_form.html` | Formulario crear/editar pedido |
| `pedido_detail.html` | Detalle de pedido con productos y total |
| `confirm_delete.html` | Confirmación de eliminación |

---

## Paginación

Implementada con el `Paginator` de Django en todas las vistas de listado:

```python
from django.core.paginator import Paginator

def cliente_list(request):
    clientes = Cliente.objects.all().order_by('nombre')
    paginator = Paginator(clientes, 10)  # 10 registros por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'gestion/cliente_list.html', {'page_obj': page_obj})
```

Se muestran **10 registros por página** en clientes, productos y pedidos.

---

## SweetAlert2

Integrado en `base.html` via CDN para confirmaciones antes de Eliminar y Editar:

```html
<script src="https://cdn.jsdelivr.net/npm/sweetalert2@11"></script>
```

```javascript
function confirmarEliminar(formId, nombre) {
    Swal.fire({
        title: '¿Eliminar?',
        text: `¿Seguro que deseas eliminar "${nombre}"?`,
        icon: 'warning',
        showCancelButton: true,
        confirmButtonText: 'Sí, eliminar',
        cancelButtonText: 'Cancelar'
    }).then((result) => {
        if (result.isConfirmed) {
            document.getElementById(formId).submit();
        }
    });
}
```

Uso en templates:
- **Eliminar:** `onclick="confirmarEliminar('form-id', 'nombre')"`
- **Editar:** `onclick="confirmarEditar('url', 'nombre')"`

---

## Exportación PDF y Excel

### PDF (usando fpdf2)

```python
from fpdf import FPDF

def export_pedidos_pdf(request):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'Listado de Pedidos', ln=True, align='C')
    # ... agregar filas de pedidos
    response = HttpResponse(bytes(pdf.output()), content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="pedidos.pdf"'
    return response
```

### Excel (usando openpyxl)

```python
import openpyxl
from django.http import HttpResponse

def export_pedidos_excel(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Pedidos'
    ws.append(['#', 'Cliente', 'Fecha', 'Estado', 'Total'])
    for pedido in Pedido.objects.all():
        ws.append([pedido.id, pedido.cliente.nombre, str(pedido.fecha), pedido.estado, str(pedido.total())])
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="pedidos.xlsx"'
    wb.save(response)
    return response
```

---

## Reglas de negocio

| Regla | Implementación |
|-------|----------------|
| Stock no puede ser negativo | `PositiveIntegerField` + validación en form |
| Cantidad no puede superar stock | `clean_cantidad()` en `DetallePedidoForm` |
| Subtotal calculado automáticamente | Método `save()` en `DetallePedido` |
| No eliminar cliente con pedidos | `on_delete=models.PROTECT` |
| No eliminar pedido con detalles | Verificación en vista + alerta SweetAlert2 |
| Estado del pedido controlado | `choices=ESTADOS` en el modelo |

---

## Ejecutar el servidor

```bash
# Activar entorno virtual
.venv\Scripts\activate

# Crear superusuario (primera vez)
python manage.py createsuperuser

# Iniciar servidor de desarrollo
python manage.py runserver

# Acceder en el navegador:
# http://127.0.0.1:8000/
# http://127.0.0.1:8000/admin/
```

---

## Estructura del proyecto

```
crud-pedidos-django/
├── manage.py
├── requirements.txt
├── README.md
├── seed_data.py
├── myproject/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── gestion/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   ├── admin.py
│   └── migrations/
├── templates/
│   ├── base.html
│   ├── registration/
│   └── gestion/
└── static/
```

---

## Expiración de sesión

La sesión de usuario expira después de **2 semanas (1,209,600 segundos)**, configurado en `settings.py`:

```python
SESSION_COOKIE_AGE = 1209600  # 14 días en segundos
```

---

*Taller desarrollado para el programa ADSO - SENA*
