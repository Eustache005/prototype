from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth import authenticate, login
from django.db.models import F
from store.models import *
import unicodedata
import folium
from folium import Html, Element
import requests
import math
from urllib.parse import unquote

def index(request):
    principale = Principale.objects.all()
    secondaire_all = Secondaire.objects.all()
    tertiaire_all = Tertiaire.objects.all()
    products = Product.objects.all().order_by('?')
    secondaire = Secondaire.objects.filter(principale__name__icontains="Hommes")
    tertiaire = Tertiaire.objects.filter(principale__name__icontains="Hommes",
                                         secondaire__name__icontains="Vêtements")
    products = Product.objects.filter(principale__name__icontains="Hommes",
                                      secondaire__name__icontains="Vêtements",
                                      tertiaire__name__icontains="T-shirt").order_by('?')
    number = 0
    
    query = request.GET.get('principale')
    if query:
        secondaire = Secondaire.objects.filter(principale__name__icontains=query)
        tertiaire = Tertiaire.objects.filter(principale__name__icontains=query,
                                             secondaire__name__icontains=secondaire[0].name)
        products = Product.objects.filter(principale__name__icontains=query,
                                          secondaire__name__icontains=secondaire[0].name,
                                          tertiaire__name__icontains=tertiaire[0].name).order_by('?')
    
    query_1 = request.GET.get('secondaire')
    if query_1:
        tab = query_1.split(",")
        secondaire = Secondaire.objects.filter(principale__name__icontains=tab[0])
        tertiaire = Tertiaire.objects.filter(principale__name__icontains=tab[0],
                                           secondaire__name__icontains=tab[1])
        products = Product.objects.filter(principale__name__icontains=tab[0],
                                          secondaire__name__icontains=tab[1],
                                          tertiaire__name__icontains=tertiaire[0].name).order_by('?')
    
    query_2= request.GET.get('tertiaire')
    if query_2:
        tab = query_2.split(",")
        secondaire = Secondaire.objects.filter(principale__name__icontains=tab[0])
        tertiaire = Tertiaire.objects.filter(principale__name__icontains=tab[0],
                                           secondaire__name__icontains=tab[1])
        products = Product.objects.filter(principale__name__icontains=tab[0],
                                          secondaire__name__icontains=tab[1],
                                          tertiaire__name__icontains=tab[2]).order_by('?')
    
    if 'cart_id' in request.session:
        cart_id = request.session['cart_id']
        cart, created = Cart.objects.get_or_create(id = cart_id)
        if created:
            del request.session['cart_id']
            request.session['cart_id'] = cart_id
    else:
        cart = Cart.objects.create()
        request.session['cart_id'] = cart.id
    cart_id = request.session['cart_id']
    cart = Cart.objects.get(id=cart_id)

    if request.method == 'POST':
        user = Customer()
        user.name = request.POST.get('name')
        user.surname = request.POST.get('surname')
        user.telephone = request.POST.get('phonenumber')
        user.cart = cart
        if user.name:
            user.save()
    
    user = Customer.objects.filter(cart=cart)
    orders = Order.objects.filter(cart=cart)
    if user :
        if orders.exists():
            total = 0
            reservation = 0
            number = orders.count()
            for order in orders:
                total += order.total
            reservation = int(total*10/100)
            return render(request, 'store/index.html',
                          context={"products": products,
                                   "principale":principale,
                                   "secondaire": secondaire,
                                   "tertiaire": tertiaire,
                                   "secondaire_all":secondaire_all,
                                   'orders': orders,
                                   "name": user[0].name,
                                   "surname": user[0].surname,
                                   "phonenumber": user[0].telephone,
                                   'total': total,
                                   'reservation': reservation,
                                   'number':number,
                                   })
        else :
            return render(request, 'store/index.html',
                          context={"products": products,
                                   "principale":principale,
                                   "secondaire": secondaire,
                                   "tertiaire": tertiaire,
                                   "secondaire_all":secondaire_all,
                                   "name": user[0].name,
                                   "surname": user[0].surname,
                                   "phonenumber": user[0].telephone,
                                   })
    if orders.exists():
        total = 0
        reservation = 0
        number = orders.count()
        for order in orders:
            total += order.total
        reservation = int(total*10/100)
        return render(request, 'store/index.html',
                          context={"products": products,
                                   "principale":principale,
                                   "secondaire": secondaire,
                                   "tertiaire": tertiaire,
                                   "secondaire_all":secondaire_all,
                                   'orders': orders,
                                   'total': total,
                                   'reservation': reservation,
                                   'number':number,
                                   })
    
    return render(request, 'store/index.html',
                  context={"products": products,
                           "principale":principale,
                           "secondaire": secondaire,
                           "tertiaire": tertiaire,
                           "secondaire_all":secondaire_all,
                           })

def product_search(request):
    query = request.GET.get('q')
    if query:
        products = Product.objects.filter(tertiaire__name__icontains=query).order_by('?')
        print(products)
    if products.count() > 0:
        return render(request, 'store/search.html',
                      context={"products": products,
                               "query": query
                               })
    else:
        return redirect(reverse('index'))
        

def mapping(request):
    return render(request, 'store/map.html')
    

def add_to_cart(request):
    if request.method == "POST":
        quantity = int(request.POST.get('quantity', 1))
        code = request.POST.get('code')
    product = get_object_or_404(Product, code=code)
    if 'cart_id' in request.session:
        cart_id = request.session['cart_id']
        cart, created = Cart.objects.get_or_create(id = cart_id)
        if created:
            del request.session['cart_id']
            request.session['cart_id'] = cart_id
    else:
        cart = Cart.objects.create()
        request.session['cart_id'] = cart.id
    order, created = Order.objects.get_or_create(cart=cart, ordered=False, product=product)
    
    if created:
        order.quantity += quantity-1
        order.total = order.quantity*order.product.price
        product.stock -= 1
        product.save()
    else:
        order.quantity += quantity
        order.total = order.quantity*order.product.price
        product.stock -= 1
        product.save()
    order.save()
    return redirect(reverse("index") + f'?tertiaire={product.principale.name}%2C{product.secondaire.name}%2C{product.tertiaire.name}')

def update_cart(request, order_id):
    cart_id = request.session['cart_id']
    cart = Cart.objects.get(id=cart_id)
    item = Order.objects.get(pk=order_id, cart=cart)
    product = Product.objects.filter(code__icontains=item.product.code)
    print(item.product.name)
    quantity = int(request.POST.get('quantity_modify', item.quantity))
    if quantity == 0:
        product = Product.objects.filter(code__icontains=item.product.code).update(stock=F("stock")+item.quantity)
        item.delete()
    else:
        if (quantity-item.quantity) >= product[0].stock:
            quantity = item.quantity+product[0].stock
            product = Product.objects.filter(code__icontains=item.product.code).update(stock=F("stock")+item.quantity)
        item.quantity = quantity
        product = Product.objects.filter(code__icontains=item.product.code).update(stock=F("stock")-item.quantity)
        item.total = item.quantity*item.product.price
        item.save()   
    return redirect(reverse("cart"))

def remove_from_cart(request, order_id):
    cart_id = request.session['cart_id']
    cart = Cart.objects.get(id=cart_id)
    item = Order.objects.get(pk=order_id, cart=cart)
    print(item.product.name, 'supprimé')
    product = Product.objects.filter(code__icontains=item.product.code).update(stock=F("stock")+item.quantity)
    item.delete()
    return redirect(reverse("cart"))

def cart(request):
    secondaire_all = Secondaire.objects.all()
    cart_id = request.session['cart_id']
    cart = Cart.objects.get(id=cart_id)
    orders = Order.objects.filter(cart=cart)
    if orders:
        total = 0
        reservation = 0
        option = request.GET.get('option')
        for order in orders:
            total += order.total
        reservation = int(total*10/100)
        return render(request, 'store/cart.html',
                          context={'orders': orders,
                                   'total': total,
                                   'reservation': reservation,
                                   'option':option,
                                   })
    else :
        return render(request, 'store/cart.html')

def send_to_email(request):
    from_email = 'eustachebandon2005@gmail.com'
    if request.method == 'POST':
        cart_id = request.session['cart_id']
        cart = Cart.objects.get(id=cart_id)
        customer = Customer.objects.filter(cart=cart)
        option = request.POST.get('option')
        print("voici l'option choisie", option)
        orders = Order.objects.filter(cart=cart)
        #to_email = supermarche.distance
        subject = 'Nouvelle commande'
        body = 'Commande initiée\n'
        body+='-'*20
        body+= f'\nNom et prenom : {customer[0].name} {customer[0].surname}\nNuméro : {customer[0].telephone}\n'
        body+='-'*52
        total = 0
        reservation = 0
        body+='\nCommande : '
        for order in orders:
            body+=f'\n. {order.quantity} {order.product.name} ............{order.total} Fcfa'
            total += order.total
        reservation = total*10/100
        body+='\n'
        body+='-'*52
        if option == "option1":
            body+='\nLe client a choisi une "réservation"'
            body+=f"\nVous devez recevoir une confirmation de transaction du numéro {customer[0].telephone} d'un montant de {reservation} Fcfa"
        if option == "option2":
            body+='\nle service choisi est "Delivery"'
            body+=f"\nVous devez recevoir une confirmation de transaction du numéro {customer[0].telephone} d'un montant de {total} Fcfa"
        print('-'*52)
        print(body)
        from django.core.mail import send_mail
        from django.conf import settings
        send_mail(
            subject,#title
            body, #message
            'settings.EMAIL_HOST_USER',
            ['eustachebandon2005@gmail.com'],
            )
        orders.delete()
    #return render(request, 'store/validation.html')
    return redirect(reverse("index"))

