"""
Formularios de la aplicación de gestión de pedidos.
Incluye validaciones de negocio: stock no negativo, campos obligatorios, etc.
"""
from django import forms
from .models import Cliente, Producto, Pedido, DetallePedido


class ClienteForm(forms.ModelForm):
    """Formulario para crear y editar clientes."""
    class Meta:
        model = Cliente
        fields = ['nombre', 'correo', 'direccion', 'telefono']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Nombre completo del cliente'
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control', 'placeholder': 'correo@ejemplo.com'
            }),
            'direccion': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Dirección completa'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Ej: 300 123 4567'
            }),
        }
        labels = {
            'nombre': 'Nombre completo',
            'correo': 'Correo electrónico',
            'direccion': 'Dirección',
            'telefono': 'Teléfono',
        }

    def clean_telefono(self):
        """Valida que el teléfono tenga al menos 7 caracteres."""
        telefono = self.cleaned_data.get('telefono', '')
        if len(telefono.strip()) < 7:
            raise forms.ValidationError("El teléfono debe tener al menos 7 dígitos.")
        return telefono


class ProductoForm(forms.ModelForm):
    """Formulario para crear y editar productos."""
    class Meta:
        model = Producto
        fields = ['nombre', 'precio', 'stock']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Nombre del producto'
            }),
            'precio': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01', 'min': '0.01', 'placeholder': '0.00'
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '0', 'placeholder': '0'
            }),
        }

    def clean_stock(self):
        """Regla de negocio: el stock no puede ser negativo."""
        stock = self.cleaned_data.get('stock')
        if stock is not None and stock < 0:
            raise forms.ValidationError("El stock no puede ser negativo.")
        return stock

    def clean_precio(self):
        """Valida que el precio sea mayor a cero."""
        precio = self.cleaned_data.get('precio')
        if precio is not None and precio <= 0:
            raise forms.ValidationError("El precio debe ser mayor a cero.")
        return precio


class PedidoForm(forms.ModelForm):
    """Formulario para crear y editar pedidos."""
    class Meta:
        model = Pedido
        fields = ['cliente', 'fecha', 'estado']
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'fecha': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date'
            }),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }


class DetallePedidoForm(forms.ModelForm):
    """Formulario para agregar productos a un pedido."""
    class Meta:
        model = DetallePedido
        fields = ['producto', 'cantidad']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select', 'id': 'id_producto'}),
            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '1', 'id': 'id_cantidad', 'placeholder': '1'
            }),
        }

    def clean(self):
        """
        Valida que la cantidad no supere el stock del producto.
        Regla de negocio: no permitir órdenes que excedan el inventario.
        """
        cleaned_data = super().clean()
        producto = cleaned_data.get('producto')
        cantidad = cleaned_data.get('cantidad')

        if producto and cantidad:
            if cantidad > producto.stock:
                raise forms.ValidationError(
                    f"Stock insuficiente. Solo hay {producto.stock} unidades de '{producto.nombre}'."
                )
            if cantidad <= 0:
                raise forms.ValidationError("La cantidad debe ser mayor a cero.")
        return cleaned_data
