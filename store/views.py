from django.shortcuts import render
from .models import Product, Order
from django.shortcuts import redirect, get_object_or_404
from django.db.models import Q

def product_list(request):
    category_name = request.GET.get('category')
    search_query = request.GET.get('search')
    
    products = Product.objects.filter(is_sold=False)
    
    if category_name:
        products = products.filter(category=category_name)
    
    if search_query:
        # This searches for the word in the Name OR the Description
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
        
    return render(request, 'store/product_list.html', {'products': products})

def add_to_cart(request, product_id):
    # Get the cart from the session, or create an empty list if it doesn't exist
    cart = request.session.get('cart', [])
    
    # Add the product ID to the cart list if it's not already there
    if product_id not in cart:
        cart.append(product_id)
    
    request.session['cart'] = cart
    return redirect('product_list')

def cart_summary(request):
    # Get the list of product IDs from the session
    cart_ids = request.session.get('cart', [])
    
    # Fetch all products whose IDs are in that list
    products = Product.objects.filter(id__in=cart_ids)
    
    # Calculate the total price
    total = sum(product.price for product in products)
    
    return render(request, 'store/cart_summary.html', {
        'products': products,
        'total': total
    })

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', [])
    if product_id in cart:
        cart.remove(product_id)
        request.session['cart'] = cart
    return redirect('cart_summary')

def checkout(request):
    cart_ids = request.session.get('cart', [])
    products = Product.objects.filter(id__in=cart_ids)
    total = sum(p.price for p in products)

    if request.method == 'POST':
        # 1. Create the main Order record
        order = Order.objects.create(
            full_name=request.POST.get('name'),
            address=request.POST.get('address'),
            total_paid=total
        )
        
        # 2. Manually create OrderItem for each product to save the price
        # This replaces: order.items.set(products)
        from .models import OrderItem # Ensure you import this
        
        for product in products:
            OrderItem.objects.create(
                order=order,
                product=product,
                price=product.price,  # This fixes the (1048, "Column 'price' cannot be null") error
                quantity=1            # You can adjust this if you add quantity logic later
            )
        
        # 3. Mark items as SOLD
        products.update(is_sold=True)
        
        # 4. Clear the cart
        request.session['cart'] = []
        
        return render(request, 'store/success.html')

    return render(request, 'store/checkout.html', {'products': products, 'total': total})