"""
Vistas CRUD de la aplicación de gestión de pedidos.
Incluye: Clientes, Productos, Pedidos, Detalles y Exportación PDF/Excel.
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.db import IntegrityError
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache

from .models import Cliente, Producto, Pedido, DetallePedido
from .forms import ClienteForm, ProductoForm, PedidoForm, DetallePedidoForm

# --- Librerías para exportación ---
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from fpdf import FPDF
from datetime import date


# ============================================================
#  DASHBOARD
# ============================================================
@login_required
@never_cache
def dashboard(request):
    """Vista principal con resumen del sistema."""
    context = {
        'total_clientes': Cliente.objects.count(),
        'total_productos': Producto.objects.count(),
        'total_pedidos': Pedido.objects.count(),
        'pedidos_pendientes': Pedido.objects.filter(estado='Pendiente').count(),
        'pedidos_enviados': Pedido.objects.filter(estado='Enviado').count(),
        'pedidos_entregados': Pedido.objects.filter(estado='Entregado').count(),
        'ultimos_pedidos': Pedido.objects.select_related('cliente').order_by('-creado_en')[:5],
    }
    return render(request, 'gestion/dashboard.html', context)


# ============================================================
#  CLIENTES - CRUD COMPLETO
# ============================================================
@login_required
@never_cache
def cliente_list(request):
    """Lista todos los clientes con búsqueda y paginación (10 por página)."""
    query = request.GET.get('q', '')
    clientes = Cliente.objects.all()
    if query:
        clientes = clientes.filter(
            Q(nombre__icontains=query) |
            Q(correo__icontains=query) |
            Q(telefono__icontains=query)
        )
    paginator = Paginator(clientes, 10)  # 10 clientes por página
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'gestion/cliente_list.html', {
        'page_obj': page_obj,
        'query': query,
        'total': clientes.count(),
    })


@login_required
@never_cache
def cliente_create(request):
    """Crea un nuevo cliente."""
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f"✅ Cliente '{form.cleaned_data['nombre']}' creado exitosamente.")
            return redirect('cliente_list')
        else:
            messages.error(request, "❌ Por favor corrige los errores del formulario.")
    else:
        form = ClienteForm()
    return render(request, 'gestion/cliente_form.html', {
        'form': form,
        'titulo': 'Nuevo Cliente',
        'accion': 'Crear',
        'breadcrumb': [('Clientes', 'cliente_list'), ('Nuevo', None)],
    })


@login_required
@never_cache
def cliente_update(request, pk):
    """Actualiza un cliente existente."""
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, f"✅ Cliente '{cliente.nombre}' actualizado exitosamente.")
            return redirect('cliente_list')
        else:
            messages.error(request, "❌ Por favor corrige los errores del formulario.")
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'gestion/cliente_form.html', {
        'form': form,
        'titulo': f'Editar Cliente: {cliente.nombre}',
        'accion': 'Actualizar',
        'objeto': cliente,
        'breadcrumb': [('Clientes', 'cliente_list'), ('Editar', None)],
    })


@login_required
@never_cache
def cliente_delete(request, pk):
    """Elimina un cliente. Está protegido si tiene pedidos activos."""
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        try:
            nombre = cliente.nombre
            cliente.delete()
            messages.success(request, f"🗑️ Cliente '{nombre}' eliminado exitosamente.")
        except Exception:
            messages.error(request, "❌ No se puede eliminar: el cliente tiene pedidos asociados.")
        return redirect('cliente_list')
    return render(request, 'gestion/confirm_delete.html', {
        'objeto': cliente,
        'titulo': 'Eliminar Cliente',
        'mensaje': f"¿Estás seguro de que deseas eliminar al cliente <strong>{cliente.nombre}</strong>?",
        'cancel_url': 'cliente_list',
    })


@login_required
@never_cache
def cliente_detail(request, pk):
    """Muestra el detalle de un cliente y sus pedidos."""
    cliente = get_object_or_404(Cliente, pk=pk)
    pedidos = cliente.pedidos.all().order_by('-fecha')
    return render(request, 'gestion/cliente_detail.html', {
        'cliente': cliente,
        'pedidos': pedidos,
    })


# ============================================================
#  PRODUCTOS - CRUD COMPLETO
# ============================================================
@login_required
@never_cache
def producto_list(request):
    """Lista todos los productos con búsqueda y paginación (10 por página)."""
    query = request.GET.get('q', '')
    productos = Producto.objects.all()
    if query:
        productos = productos.filter(nombre__icontains=query)
    paginator = Paginator(productos, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'gestion/producto_list.html', {
        'page_obj': page_obj,
        'query': query,
        'total': productos.count(),
    })


@login_required
@never_cache
def producto_create(request):
    """Crea un nuevo producto."""
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f"✅ Producto '{form.cleaned_data['nombre']}' creado exitosamente.")
            return redirect('producto_list')
        else:
            messages.error(request, "❌ Por favor corrige los errores del formulario.")
    else:
        form = ProductoForm()
    return render(request, 'gestion/producto_form.html', {
        'form': form,
        'titulo': 'Nuevo Producto',
        'accion': 'Crear',
        'breadcrumb': [('Productos', 'producto_list'), ('Nuevo', None)],
    })


@login_required
@never_cache
def producto_update(request, pk):
    """Actualiza un producto existente."""
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, f"✅ Producto '{producto.nombre}' actualizado exitosamente.")
            return redirect('producto_list')
        else:
            messages.error(request, "❌ Por favor corrige los errores del formulario.")
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'gestion/producto_form.html', {
        'form': form,
        'titulo': f'Editar Producto: {producto.nombre}',
        'accion': 'Actualizar',
        'objeto': producto,
        'breadcrumb': [('Productos', 'producto_list'), ('Editar', None)],
    })


@login_required
@never_cache
def producto_delete(request, pk):
    """Elimina un producto."""
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        try:
            nombre = producto.nombre
            producto.delete()
            messages.success(request, f"🗑️ Producto '{nombre}' eliminado exitosamente.")
        except Exception:
            messages.error(request, "❌ No se puede eliminar: el producto está en pedidos activos.")
        return redirect('producto_list')
    return render(request, 'gestion/confirm_delete.html', {
        'objeto': producto,
        'titulo': 'Eliminar Producto',
        'mensaje': f"¿Estás seguro de que deseas eliminar el producto <strong>{producto.nombre}</strong>?",
        'cancel_url': 'producto_list',
    })


# ============================================================
#  PEDIDOS - CRUD COMPLETO
# ============================================================
@login_required
@never_cache
def pedido_list(request):
    """Lista todos los pedidos con filtro por estado y paginación (10 por página)."""
    query = request.GET.get('q', '')
    estado_filter = request.GET.get('estado', '')
    pedidos = Pedido.objects.select_related('cliente').all()

    if query:
        pedidos = pedidos.filter(
            Q(cliente__nombre__icontains=query) |
            Q(id__icontains=query)
        )
    if estado_filter:
        pedidos = pedidos.filter(estado=estado_filter)

    paginator = Paginator(pedidos, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'gestion/pedido_list.html', {
        'page_obj': page_obj,
        'query': query,
        'estado_filter': estado_filter,
        'total': pedidos.count(),
        'estados': Pedido.ESTADO_CHOICES,
    })


@login_required
@never_cache
def pedido_create(request):
    """Crea un nuevo pedido."""
    if request.method == 'POST':
        form = PedidoForm(request.POST)
        if form.is_valid():
            pedido = form.save()
            messages.success(request, f"✅ Pedido #{pedido.id} creado exitosamente.")
            return redirect('pedido_detail', pk=pedido.pk)
        else:
            messages.error(request, "❌ Por favor corrige los errores del formulario.")
    else:
        form = PedidoForm(initial={'fecha': date.today()})
    return render(request, 'gestion/pedido_form.html', {
        'form': form,
        'titulo': 'Nuevo Pedido',
        'accion': 'Crear',
        'breadcrumb': [('Pedidos', 'pedido_list'), ('Nuevo', None)],
    })


@login_required
@never_cache
def pedido_update(request, pk):
    """Actualiza un pedido existente."""
    pedido = get_object_or_404(Pedido, pk=pk)
    if request.method == 'POST':
        form = PedidoForm(request.POST, instance=pedido)
        if form.is_valid():
            form.save()
            messages.success(request, f"✅ Pedido #{pedido.id} actualizado exitosamente.")
            return redirect('pedido_detail', pk=pedido.pk)
        else:
            messages.error(request, "❌ Por favor corrige los errores del formulario.")
    else:
        form = PedidoForm(instance=pedido)
    return render(request, 'gestion/pedido_form.html', {
        'form': form,
        'titulo': f'Editar Pedido #{pedido.id}',
        'accion': 'Actualizar',
        'objeto': pedido,
        'breadcrumb': [('Pedidos', 'pedido_list'), (f'Pedido #{pk}', None)],
    })


@login_required
@never_cache
def pedido_delete(request, pk):
    """Elimina un pedido y todos sus detalles (CASCADE)."""
    pedido = get_object_or_404(Pedido, pk=pk)
    if request.method == 'POST':
        if pedido.detalles.exists():
            messages.error(request, "❌ No se puede eliminar: el pedido contiene productos.")
            return redirect('pedido_list')
        
        pedido_id = pedido.id
        pedido.delete()
        messages.success(request, f"🗑️ Pedido #{pedido_id} eliminado exitosamente.")
        return redirect('pedido_list')
    return render(request, 'gestion/confirm_delete.html', {
        'objeto': pedido,
        'titulo': 'Eliminar Pedido',
        'mensaje': f"¿Estás seguro de que deseas eliminar el <strong>Pedido #{pedido.id}</strong> de {pedido.cliente.nombre}? Esta acción eliminará también todos sus detalles.",
        'cancel_url': 'pedido_list',
    })


@login_required
@never_cache
def pedido_detail(request, pk):
    """Muestra el detalle de un pedido y gestiona los productos del mismo."""
    pedido = get_object_or_404(Pedido, pk=pk)
    detalles = pedido.detalles.select_related('producto').all()

    if request.method == 'POST':
        form = DetallePedidoForm(request.POST)
        if form.is_valid():
            detalle = form.save(commit=False)
            detalle.pedido = pedido
            detalle.save()
            messages.success(request, f"✅ Producto '{detalle.producto.nombre}' agregado al pedido.")
            return redirect('pedido_detail', pk=pk)
        else:
            messages.error(request, "❌ Error al agregar producto. Verifica el stock disponible.")
    else:
        form = DetallePedidoForm()

    return render(request, 'gestion/pedido_detail.html', {
        'pedido': pedido,
        'detalles': detalles,
        'form': form,
        'total': pedido.total(),
    })


@login_required
@never_cache
def detalle_delete(request, pk):
    """Elimina un detalle de pedido específico."""
    detalle = get_object_or_404(DetallePedido, pk=pk)
    pedido_pk = detalle.pedido.pk
    if request.method == 'POST':
        detalle.delete()
        messages.success(request, "🗑️ Producto eliminado del pedido.")
        return redirect('pedido_detail', pk=pedido_pk)
    return render(request, 'gestion/confirm_delete.html', {
        'objeto': detalle,
        'titulo': 'Eliminar producto del pedido',
        'mensaje': f"¿Deseas eliminar <strong>{detalle.producto.nombre}</strong> de este pedido?",
        'cancel_url': None,
        'cancel_pk': pedido_pk,
        'cancel_view': 'pedido_detail',
    })


# ============================================================
#  EXPORTACIÓN DE DATOS - PDF y EXCEL
# ============================================================

@login_required
@never_cache
def export_pedidos_excel(request):
    """Exporta la lista de pedidos a un archivo Excel (.xlsx)."""
    pedidos = Pedido.objects.select_related('cliente').all().order_by('-fecha')

    # Crear workbook y hoja
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Pedidos"

    # Estilos
    header_fill = PatternFill(start_color="1e3a5f", end_color="1e3a5f", fill_type="solid")
    header_font = Font(name='Calibri', bold=True, color="FFFFFF", size=12)
    header_alignment = Alignment(horizontal='center', vertical='center')
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Título del reporte
    ws.merge_cells('A1:F1')
    ws['A1'] = "REPORTE DE PEDIDOS - SISTEMA DE GESTIÓN"
    ws['A1'].font = Font(name='Calibri', bold=True, size=14, color="1e3a5f")
    ws['A1'].alignment = Alignment(horizontal='center')

    ws.merge_cells('A2:F2')
    ws['A2'] = f"Generado el: {date.today().strftime('%d/%m/%Y')}"
    ws['A2'].font = Font(name='Calibri', italic=True, size=10, color="666666")
    ws['A2'].alignment = Alignment(horizontal='center')

    # Encabezados de columnas
    headers = ['# Pedido', 'Cliente', 'Fecha', 'Estado', 'Total Productos', 'Total ($)']
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col_num, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_alignment
        cell.border = border

    # Datos de pedidos
    for row_num, pedido in enumerate(pedidos, 5):
        total_productos = pedido.detalles.count()
        total_monto = pedido.total()

        # Color alternado de filas
        fill_color = "EBF5FB" if row_num % 2 == 0 else "FFFFFF"
        row_fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")

        row_data = [
            pedido.id,
            pedido.cliente.nombre,
            pedido.fecha.strftime('%d/%m/%Y'),
            pedido.estado,
            total_productos,
            float(total_monto),
        ]
        for col_num, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_num, column=col_num, value=value)
            cell.fill = row_fill
            cell.border = border
            cell.alignment = Alignment(horizontal='center' if col_num != 2 else 'left')

    # Ajustar anchos de columna
    column_widths = [12, 35, 15, 15, 18, 15]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = width

    # Preparar respuesta HTTP
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="pedidos_{date.today()}.xlsx"'
    wb.save(response)
    return response


@login_required
@never_cache
def export_pedidos_pdf(request):
    """Exporta la lista de pedidos a un archivo PDF."""
    pedidos = Pedido.objects.select_related('cliente').all().order_by('-fecha')

    # Crear PDF con FPDF2
    pdf = FPDF()
    pdf.add_page()

    # Encabezado
    pdf.set_fill_color(30, 58, 95)
    pdf.rect(0, 0, 210, 40, 'F')
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_y(10)
    pdf.cell(0, 10, "REPORTE DE PEDIDOS", align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 8, "Sistema de Gestión de Pedidos", align='C', new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, f"Generado: {date.today().strftime('%d/%m/%Y')}", align='C', new_x="LMARGIN", new_y="NEXT")

    pdf.ln(15)

    # Encabezados de tabla
    pdf.set_fill_color(52, 152, 219)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 10)

    col_widths = [15, 65, 30, 35, 45]
    headers = ['#', 'Cliente', 'Fecha', 'Estado', 'Total ($)']
    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 10, header, border=1, align='C', fill=True)
    pdf.ln()

    # Filas de datos
    pdf.set_font("Helvetica", size=9)
    fill = False
    for pedido in pedidos:
        if fill:
            pdf.set_fill_color(235, 245, 251)
        else:
            pdf.set_fill_color(255, 255, 255)
        pdf.set_text_color(0, 0, 0)

        row_data = [
            str(pedido.id),
            pedido.cliente.nombre[:30],  # Truncar nombre largo
            pedido.fecha.strftime('%d/%m/%Y'),
            pedido.estado,
            f"${pedido.total():,.2f}",
        ]
        aligns = ['C', 'L', 'C', 'C', 'R']
        for i, value in enumerate(row_data):
            pdf.cell(col_widths[i], 8, value, border=1, align=aligns[i], fill=True)
        pdf.ln()
        fill = not fill

    # Pie de página
    pdf.ln(10)
    pdf.set_text_color(128, 128, 128)
    pdf.set_font("Helvetica", "I", 8)
    pdf.cell(0, 5, f"Total de pedidos: {pedidos.count()}", align='C')

    # Preparar respuesta
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="pedidos_{date.today()}.pdf"'
    response.write(bytes(pdf.output()))
    return response


@login_required
@never_cache
def export_clientes_excel(request):
    """Exporta el listado de clientes a Excel."""
    clientes = Cliente.objects.all().order_by('nombre')

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Clientes"

    header_fill = PatternFill(start_color="1e3a5f", end_color="1e3a5f", fill_type="solid")
    header_font = Font(name='Calibri', bold=True, color="FFFFFF", size=12)

    ws.merge_cells('A1:E1')
    ws['A1'] = f"REPORTE DE CLIENTES - {date.today().strftime('%d/%m/%Y')}"
    ws['A1'].font = Font(bold=True, size=14, color="1e3a5f")
    ws['A1'].alignment = Alignment(horizontal='center')

    headers = ['ID', 'Nombre', 'Correo', 'Teléfono', 'Dirección']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')

    for row, cliente in enumerate(clientes, 4):
        ws.cell(row=row, column=1, value=cliente.id)
        ws.cell(row=row, column=2, value=cliente.nombre)
        ws.cell(row=row, column=3, value=cliente.correo)
        ws.cell(row=row, column=4, value=cliente.telefono)
        ws.cell(row=row, column=5, value=cliente.direccion)

    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 35
    ws.column_dimensions['D'].width = 18
    ws.column_dimensions['E'].width = 45

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="clientes_{date.today()}.xlsx"'
    wb.save(response)
    return response


@login_required
@never_cache
def export_productos_excel(request):
    """Exporta el listado de productos a Excel."""
    productos = Producto.objects.all().order_by('nombre')

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Productos"

    header_fill = PatternFill(start_color="1e3a5f", end_color="1e3a5f", fill_type="solid")
    header_font = Font(name='Calibri', bold=True, color="FFFFFF", size=12)

    ws.merge_cells('A1:D1')
    ws['A1'] = f"REPORTE DE PRODUCTOS - {date.today().strftime('%d/%m/%Y')}"
    ws['A1'].font = Font(bold=True, size=14, color="1e3a5f")
    ws['A1'].alignment = Alignment(horizontal='center')

    headers = ['ID', 'Nombre', 'Precio', 'Stock']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')

    for row, producto in enumerate(productos, 4):
        ws.cell(row=row, column=1, value=producto.id)
        ws.cell(row=row, column=2, value=producto.nombre)
        ws.cell(row=row, column=3, value=float(producto.precio))
        ws.cell(row=row, column=4, value=producto.stock)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="productos_{date.today()}.xlsx"'
    wb.save(response)
    return response

# ============================================================
#  REGISTRO DE USUARIOS
# ============================================================
from django.contrib.auth.forms import UserCreationForm

@never_cache
def registro_usuario(request):
    """Vista pública para registrar un nuevo usuario en el sistema."""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "🎉 Cuenta creada exitosamente. ¡Ahora puedes iniciar sesión!")
            return redirect('login')
        else:
            messages.error(request, "❌ Error al crear la cuenta. Revisa los datos.")
    else:
        form = UserCreationForm()
        
    return render(request, 'registration/registro.html', {'form': form})
