"""
Modelos de la aplicación de gestión de pedidos.
Define las entidades: Cliente, Producto, Pedido, DetallePedido.
"""
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Cliente(models.Model):
    """
    Modelo que representa a un cliente del sistema.
    Un cliente puede tener múltiples pedidos (relación 1:N).
    """
    nombre = models.CharField(max_length=150, verbose_name="Nombre completo")
    correo = models.EmailField(unique=True, verbose_name="Correo electrónico")
    direccion = models.TextField(verbose_name="Dirección")
    telefono = models.CharField(max_length=20, verbose_name="Teléfono")
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de registro")

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    """
    Modelo que representa un producto disponible en el sistema.
    Regla de negocio: el stock no puede ser negativo.
    """
    nombre = models.CharField(max_length=200, verbose_name="Nombre del producto")
    precio = models.DecimalField(
        max_digits=10, decimal_places=2,
        verbose_name="Precio unitario",
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name="Stock disponible"
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de registro")

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} (Stock: {self.stock})"


class Pedido(models.Model):
    """
    Modelo que representa un pedido realizado por un cliente.
    El estado puede ser: Pendiente, Enviado o Entregado.
    Un pedido tiene muchos productos a través de DetallePedido (N:M).
    """
    ESTADO_CHOICES = [
        ('Pendiente', 'Pendiente'),
        ('Enviado', 'Enviado'),
        ('Entregado', 'Entregado'),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,  # No eliminar cliente si tiene pedidos
        related_name='pedidos',
        verbose_name="Cliente"
    )
    fecha = models.DateField(verbose_name="Fecha del pedido")
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='Pendiente',
        verbose_name="Estado"
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de creación")
    actualizado_en = models.DateTimeField(auto_now=True, verbose_name="Última actualización")

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ['-fecha']

    def __str__(self):
        return f"Pedido #{self.id} - {self.cliente.nombre} ({self.estado})"

    def total(self):
        """Calcula el total sumando los subtotales de todos los detalles."""
        return sum(detalle.subtotal for detalle in self.detalles.all())


class DetallePedido(models.Model):
    """
    Tabla intermedia que relaciona Pedido y Producto (N:M).
    El subtotal se calcula automáticamente como cantidad * precio del producto.
    Regla de negocio: la cantidad no puede superar el stock del producto.
    """
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='detalles',
        verbose_name="Pedido"
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='detalles',
        verbose_name="Producto"
    )
    cantidad = models.PositiveIntegerField(
        verbose_name="Cantidad",
        validators=[MinValueValidator(1)]
    )
    subtotal = models.DecimalField(
        max_digits=12, decimal_places=2,
        editable=False,
        default=Decimal('0.00'),
        verbose_name="Subtotal"
    )

    class Meta:
        verbose_name = "Detalle de Pedido"
        verbose_name_plural = "Detalles de Pedido"

    def save(self, *args, **kwargs):
        """Calcula el subtotal automáticamente antes de guardar."""
        self.subtotal = self.cantidad * self.producto.precio
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.cantidad} x {self.producto.nombre} = ${self.subtotal}"
