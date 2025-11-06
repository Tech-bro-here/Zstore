from django.shortcuts import render,redirect,get_object_or_404
from .models import *
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User,auth
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.db.models import Sum
from .models import UserPurchase
from django.http import JsonResponse
from decimal import Decimal
from django.contrib.messages import get_messages
import re

# Create your views here.
def home(request):
    return render(request,'home.html')


def loginpage(request):
    return render(request,'loginpage.html')


def login_fun(request):
    if request.method == 'POST':
        username = request.POST['uname']
        password = request.POST['pass']
        user = auth.authenticate(username=username, password=password)
        if user is not None:
            if user.is_authenticated:  # Check if the user is authenticated
                if user.is_staff:
                    login(request, user)
                    request.session['user'] = user.username  # Set user session variable
                    return redirect('adminhome')
                else:
                    login(request, user)
                    request.session['user'] = user.username  # Set user session variable
                    messages.info(request, f'Welcome {user}')
                    return redirect('userhome')  # Redirect to techhome after login
            
        else:
            messages.info(request, 'Invalid Username or Password')
            return redirect('loginpage')
    return render(request,'loginpage.html')


@login_required
def adminhome(request):
    if not request.user.is_staff:
        return redirect('userhome')

    total_products = Product.objects.count()
    total_orders = Order.objects.count()

    return render(request, 'adminhome.html', {
        'total_products': total_products,
        'total_orders': total_orders
    })


def userhome(request):
    return render(request,'userhome.html')



def add_category(request):
    return render(request,'add_category.html')


def add_category_fun(request):
    if request.method == 'POST':
        category = request.POST['cname']
        description = request.POST['desc']
        cat = Category(name=category, description=description)
        cat.save()
        messages.success(request, f"Category '{category}' added successfully!")
        return redirect('add_category')
    return redirect('add_category')
    

def add_products(request):
     category=Category.objects.all()
     return render(request,'add_products.html',{'categories':category})


def add_product_fun(request):
    if request.method == 'POST':
        product = request.POST['pdtname']
        descr = request.POST['desc']
        quantity = request.POST['quantity']
        rate = request.POST['price']
        category = request.POST['cat']
        image = request.FILES.get('img')
        cat = Category.objects.get(id=category)
        prod = Product(category=cat, name=product, description=descr, price=rate, stock=quantity, image=image)
        prod.save()
        Inventory.objects.create(product=prod, total_stock=quantity)
        messages.success(request, f"Product '{product}' added successfully!")
        return redirect('add_products')
    return redirect('add_products')
    


def view_products(request):
    products = Product.objects.all()  # Changed variable name
    return render(request, 'view_products.html', {'product': products})  # Match template




def edit_product(request, id):
    product = get_object_or_404(Product, id=id)
    categories = Category.objects.all()
    return render(request, 'edit_product.html', {'product': product, 'categories': categories})


def edit_product_fun(request, id):
    product = get_object_or_404(Product, id=id)
    categories = Category.objects.all()

    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.description = request.POST.get('desc')
        product.stock = request.POST.get('stock')
        product.price = request.POST.get('price')

        category_id = request.POST.get('cat')
        if category_id:
            product.category = Category.objects.get(id=category_id)

        if request.FILES.get('img'):
            product.image = request.FILES.get('img')

        product.save()
        messages.success(request, f"Product '{product.name}' updated successfully!")
        return redirect('view_products')

    return render(request, 'edit_product.html', {'product': product, 'categories': categories})


def delete_product(request,id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    messages.success(request, "Product deleted successfully.")
    return redirect('view_products')


def signup(request):
    return render(request,'signup.html')


import re

def user_signup_fun(request):
    if request.method == 'POST':
        first_name = request.POST['fname'].strip()
        last_name = request.POST['lname'].strip()
        username = request.POST['uname'].strip()
        addr = request.POST['add'].strip()
        ag = request.POST['age'].strip()
        email = request.POST['mail'].strip()
        ph = request.POST['phone'].strip()
        password = request.POST['pass']
        cpassword = request.POST['cpass']

        # === 1. Password Match ===
        if password != cpassword:
            messages.error(request, 'Passwords do not match')
            return redirect('signup')

        # === 2. Password Strength ===
        valid, msg = is_valid_password(password)
        if not valid:
            messages.error(request, msg)
            return redirect('signup')

        # === 3. Phone: 10 digits only ===
        if not ph.isdigit() or len(ph) != 10:
            messages.error(request, 'Phone must be exactly 10 digits')
            return redirect('signup')

        # === 4. Email Format ===
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            messages.error(request, 'Please enter a valid email address')
            return redirect('signup')

        # === 5. Unique Checks ===
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken')
            return redirect('signup')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return redirect('signup')

        if Costumer.objects.filter(phone=ph).exists():
            messages.error(request, 'Phone number already registered')
            return redirect('signup')

        # === 6. Create User + Costumer ===
        try:
            user = User.objects.create_user(
                first_name=first_name,
                last_name=last_name,
                username=username,
                password=password,
                email=email
            )
            Costumer.objects.create(
                user=user,
                address=addr,
                age=ag,
                phone=ph
            )
            messages.success(request, 'Registration completed successfully!')
            return redirect('loginpage')
        except Exception as e:
            messages.error(request, 'Registration failed. Please try again.')
            return redirect('signup')

    return render(request, 'signup.html')




# @login_required
# def userhome(request):
#     products = Product.objects.all()
#     cart_count = get_cart_count(request)
#     return render(request, 'userhome.html', {'cart_count': cart_count, 'products': products})

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # BLOCK IF OUT OF STOCK
    if product.stock <= 0:
        messages.error(request, f"'{product.name}' is out of stock.")
        return redirect(request.META.get('HTTP_REFERER', 'userhome'))

    user = request.user
    quantity = int(request.POST.get('quantity', 1))

    # OPTIONAL: Block if requested > available
    if quantity > product.stock:
        messages.error(request, f"Only {product.stock} left in stock.")
        return redirect(request.META.get('HTTP_REFERER', 'userhome'))

    cart_item, created = Cart.objects.get_or_create(user=user, product=product)
    if not created:
        new_qty = cart_item.quantity + quantity
        if new_qty > product.stock:
            messages.error(request, f"Cannot add more. Only {product.stock} available.")
            return redirect(request.META.get('HTTP_REFERER', 'userhome'))
        cart_item.quantity = new_qty
    else:
        cart_item.quantity = quantity
    cart_item.save()

    # Count distinct products, not total quantities
    cart_count = Cart.objects.filter(user=user).count()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success', 'cart_count': cart_count})

    messages.success(request, f"Added {quantity} x {product.name} to cart.")
    return redirect(request.META.get('HTTP_REFERER', 'userhome'))

@login_required
def view_cart(request):
    user = request.user
    cart_items = Cart.objects.filter(user=user)
    total_price = sum(item.product.price * item.quantity for item in cart_items)
    return render(request, 'cart.html', {'cart_items': cart_items, 'total_price': total_price})





@login_required
def update_cart(request, item_id):
    cart_item = get_object_or_404(Cart, id=item_id, user=request.user)
    action = request.POST.get('action')

    if action == 'increase':
        cart_item.quantity += 1
        cart_item.save()
        messages.success(request, "Quantity increased.")
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
            messages.success(request, "Quantity decreased.")
        else:
            cart_item.delete()
            messages.success(request, "Item removed from cart.")

    return redirect('view_cart')

@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('userhome')

    total = sum(item.subtotal() for item in cart_items)
    order = Order.objects.create(user=request.user, total_amount=total)

    # Create order items and update stock/inventory
    for cart_item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=cart_item.product,
            quantity=cart_item.quantity,
            price=cart_item.product.price
        )

        # Update product stock
        product = cart_item.product
        product.stock -= cart_item.quantity
        product.save()

        # Update inventory tracking
        inventory, created = Inventory.objects.get_or_create(product=product)
        inventory.total_stock = product.stock + inventory.sold_stock  # Keep base total
        inventory.sold_stock += cart_item.quantity
        inventory.save()

    cart_items.delete()
    messages.success(request, "Order placed successfully!")
    return redirect('userhome')




def logout_fun(request):
    logout(request)
    request.session.flush()
    # Clear messages
    storage = get_messages(request)
    for _ in storage: pass  # consume all
    storage.used = True
    return redirect('loginpage')


from django.db.models import Sum

@login_required
def inventory_overview(request):
    if not request.user.is_staff:
        return redirect('userhome')

    inventory = Inventory.objects.select_related('product').all()
    return render(request, 'inventory_overview.html', {'inventory': inventory})


@login_required
def user_purchases(request):
    if not request.user.is_staff:
        return redirect('userhome')

    # Get orders with their purchases, ordered by most recent
    orders = Order.objects.select_related('user').prefetch_related('purchases__product').order_by('-date_ordered')
    return render(request, 'user_purchases.html', {'orders': orders})




@login_required
def payout_page(request):
    user = request.user
    cart_items = Cart.objects.filter(user=user)
    if not cart_items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('view_cart')

    total_price = sum((item.subtotal for item in cart_items), Decimal('0'))
    return render(request, 'payout.html', {'cart_items': cart_items, 'total_price': total_price})




@login_required
def confirm_payment(request):
    user = request.user
    cart_items = Cart.objects.filter(user=user)

    if not cart_items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('view_cart')

    # Calculate total amount for the order
    total_amount = sum(item.subtotal for item in cart_items)
    
    # Create Order first
    order = Order.objects.create(
        user=user,
        total_amount=total_amount
    )

    # Transfer cart items into UserPurchase + update Inventory
    for item in cart_items:
        product = item.product

        # Record purchase with order reference
        UserPurchase.objects.create(
            user=user,
            product=product,
            order=order,
            quantity=item.quantity,
            total_price=product.price * item.quantity
        )

        # Update inventory and product stock
        inventory, created = Inventory.objects.get_or_create(product=product)
        inventory.sold_stock += item.quantity
        inventory.total_stock = product.stock + inventory.sold_stock
        product.stock = max(0, product.stock - item.quantity)  # avoid negative
        product.save()
        inventory.save()

    cart_items.delete()
    return redirect('order_success')



@login_required
def order_success(request):
    if request.method == 'POST':
        rating_value = request.POST.get('rating')

        if not rating_value or not rating_value.isdigit():
            # Render same page with an inline warning instead of a Django message
            return render(request, 'order_success.html', {
                'error_message': "Please select a rating before submitting."
            })

        rating = int(rating_value)
        # Get the most recent order for this user
        last_order = Order.objects.filter(user=request.user).order_by('-date_ordered').first()

        if last_order:
            last_order.rating = rating
            last_order.save()

        return redirect('userhome')

    return render(request, 'order_success.html')


from django.db.models import Count

def get_cart_count(request):
    if request.user.is_authenticated:
        # Count distinct products, not total quantities
        return Cart.objects.filter(user=request.user).count()
    return 0

from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def clear_all_purchases(request):
    Order.objects.all().delete()
    messages.success(request, "All purchase records cleared.")
    return redirect('user_purchases')


@staff_member_required
def delete_selected_purchases(request):
    if request.method == "POST":
        selected_ids = request.POST.getlist('selected_orders')
        if selected_ids:
            deleted_count = Order.objects.filter(id__in=selected_ids).count()
            Order.objects.filter(id__in=selected_ids).delete()
            messages.success(request, f"{deleted_count} order(s) deleted.")
        else:
            messages.warning(request, "No items selected.")
    return redirect('user_purchases')


from django.db.models import Q

@login_required
def userhome(request):
    query = request.GET.get('q', '')
    products = Product.objects.select_related('inventory').all()
    categories = Category.objects.annotate(num_products=models.Count('product'))

    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    # Attach inventory safely
    for p in products:
        p.inventory = p.inventory if hasattr(p, 'inventory') else None

    cart_count = get_cart_count(request)
    return render(request, 'userhome.html', {
        'products': products,
        'categories': categories,
        'cart_count': cart_count
    })

@login_required
def category_view(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = category.product_set.select_related('inventory').all()
    query = request.GET.get('q', '')
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))

    # Attach inventory safely
    for p in products:
        p.inventory = p.inventory if hasattr(p, 'inventory') else None

    cart_count = get_cart_count(request)
    return render(request, 'category_view.html', {
        'category': category,
        'products': products,
        'cart_count': cart_count
    })


@login_required
def update_profile(request):
    user = request.user
    costumer = user.costumer_set.first()
    if not costumer:
        messages.error(request, "Profile not found.")
        return redirect('userhome')

    if request.method == 'POST':
        # === Get form data ===
        new_username = request.POST['uname'].strip()

        # === Existing Validations (Email, Phone, etc.) ===
        email = request.POST['mail'].strip()
        phone = request.POST['phone'].strip()

        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            messages.error(request, 'Please enter a valid email address')
            return render(request, 'update_profile.html', {'user': user, 'costumer': costumer})

        if not phone.isdigit() or len(phone) != 10:
            messages.error(request, 'Phone must be exactly 10 digits')
            return render(request, 'update_profile.html', {'user': user, 'costumer': costumer})

        if User.objects.exclude(id=user.id).filter(email=email).exists():
            messages.error(request, 'This email is already registered by another user')
            return render(request, 'update_profile.html', {'user': user, 'costumer': costumer})

        if Costumer.objects.exclude(user=user).filter(phone=phone).exists():
            messages.error(request, 'This phone number is already registered by another user')
            return render(request, 'update_profile.html', {'user': user, 'costumer': costumer})

        # === NEW: Username Validation ===
        username_exists = User.objects.exclude(id=user.id).filter(username=new_username).exists()
        is_admin_username = User.objects.filter(username=new_username, is_staff=True).exists()

        if username_exists or is_admin_username:
            if username_exists and is_admin_username:
                messages.warning(request, 'Username exists and is reserved for admin.')
            elif username_exists:
                messages.error(request, 'Username already taken by another user.')
            else:  # is_admin_username only
                messages.warning(request, 'This username is reserved for admin.')
            return render(request, 'update_profile.html', {'user': user, 'costumer': costumer})

        # === Update User ===
        user.first_name = request.POST['fname']
        user.last_name = request.POST['lname']
        user.username = new_username
        user.email = email
        user.save()

        # === Update Costumer ===
        costumer.address = request.POST['add']
        costumer.age = request.POST['age']
        costumer.phone = phone
        costumer.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('userhome')

    return render(request, 'update_profile.html', {
        'user': user,
        'costumer': costumer
    })

def about(request):
    return render(request,'about.html')

def contact(request):
    return render(request,'contact.html')

@login_required
def view_users(request):
    if not request.user.is_staff:
        return redirect('userhome')
    
    # Exclude superusers (admins)
    users = User.objects.prefetch_related('costumer_set').exclude(is_superuser=True)
    
    return render(request, 'view_users.html', {'users': users})


@login_required
def delete_user(request, user_id):
    if not request.user.is_staff:
        return redirect('userhome')
    
    user = get_object_or_404(User, id=user_id)
    
    # Prevent admin from deleting self
    if user == request.user:
        messages.error(request, "You cannot delete your own account.")
        return redirect('view_users')
    
    # Prevent deleting other admins
    if user.is_staff or user.is_superuser:
        messages.error(request, "Cannot delete admin accounts.")
        return redirect('view_users')
    
    username = user.username
    user.delete()
    messages.success(request, f"User '{username}' deleted successfully.")
    return redirect('view_users')

import re

# Helper function: Password validation
def is_valid_password(password):
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one digit."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain at least one special character."
    return True, ""


@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(Cart, id=item_id, user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f"'{product_name}' removed from cart.")
    return redirect('view_cart')