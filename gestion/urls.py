"""
URLs de la aplicación de gestión de pedidos.
Define las rutas para el CRUD de Clientes, Productos, Pedidos y Exportaciones.
"""
from django.urls import path
from . import views

urlpatterns = [
    # Dashboard principal
    path('dashboard/', views.dashboard, name='dashboard'),

    # --- Clientes ---
    path('clientes/', views.cliente_list, name='cliente_list'),
    path('clientes/nuevo/', views.cliente_create, name='cliente_create'),
    path('clientes/<int:pk>/editar/', views.cliente_update, name='cliente_update'),
    path('clientes/<int:pk>/eliminar/', views.cliente_delete, name='cliente_delete'),
    path('clientes/<int:pk>/detalle/', views.cliente_detail, name='cliente_detail'),

    # --- Productos ---
    path('productos/', views.producto_list, name='producto_list'),
    path('productos/nuevo/', views.producto_create, name='producto_create'),
    path('productos/<int:pk>/editar/', views.producto_update, name='producto_update'),
    path('productos/<int:pk>/eliminar/', views.producto_delete, name='producto_delete'),

    # --- Pedidos ---
    path('pedidos/', views.pedido_list, name='pedido_list'),
    path('pedidos/nuevo/', views.pedido_create, name='pedido_create'),
    path('pedidos/<int:pk>/editar/', views.pedido_update, name='pedido_update'),
    path('pedidos/<int:pk>/eliminar/', views.pedido_delete, name='pedido_delete'),
    path('pedidos/<int:pk>/detalle/', views.pedido_detail, name='pedido_detail'),

    # --- Detalles de Pedido ---
    path('detalles/<int:pk>/eliminar/', views.detalle_delete, name='detalle_delete'),

    # --- Exportación PDF ---
    path('export/pedidos/pdf/', views.export_pedidos_pdf, name='export_pedidos_pdf'),

    # --- Exportación Excel ---
    path('export/pedidos/excel/', views.export_pedidos_excel, name='export_pedidos_excel'),
    path('export/clientes/excel/', views.export_clientes_excel, name='export_clientes_excel'),
    path('export/productos/excel/', views.export_productos_excel, name='export_productos_excel'),

    # --- Autenticación ---
    path('registro/', views.registro_usuario, name='registro'),
]
