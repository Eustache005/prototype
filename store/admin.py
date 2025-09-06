from django.contrib import admin
from store.models import *

# Register your models here.
admin.site.site_header = "Fashion"
admin.site.site_title = "Manager"
admin.site.index_title = "Administration"

class AdminSecondaire(admin.ModelAdmin):
    list_display = ('name', 'principale')
    
class AdminTertiaire(admin.ModelAdmin):
    list_display = ('name', 'principale', 'secondaire')
    search_fields = ('name',)

class AdminProduct(admin.ModelAdmin):
    list_display = ('name', 'price')
    search_fields = ('name',)
    list_editable = ('price',)
    
class AdminOrder(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'total', 'ordered_date')
    
class AdminCustomer(admin.ModelAdmin):
    list_display = ('name', 'surname', 'telephone')

admin.site.register(Principale)
admin.site.register(Secondaire, AdminSecondaire)
admin.site.register(Tertiaire, AdminTertiaire)
admin.site.register(Product, AdminProduct)
admin.site.register(Order, AdminOrder)
admin.site.register(Cart)
admin.site.register(Customer, AdminCustomer)