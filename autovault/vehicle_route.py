"""
routes/vehicle.py  –  AutoVault vehicle upload route
Add this to your main Flask app (app.py / routes.py).
"""

import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from functools import wraps

# ── Blueprint ──────────────────────────────────────────────────────────────────
vehicle_bp = Blueprint('vehicle', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def login_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("signin"))
        return f(*args, **kwargs)
    return decorated

@vehicle_bp.route('/upload-vehicle', methods=['GET', 'POST'])
@login_required
def upload_vehicle():
    """
    GET  – render the upload form
    POST – validate, save images, store listing, redirect on success
    """
    # Import here to avoid circular imports
    from app import get_cursor, mysql
    
    errors = {}
    form_data = {}

    if request.method == 'POST':
        form_data = request.form.to_dict()

        # ── Validation ────────────────────────────────────────────────
        required_fields = {
            'brand':    (2,  'Brand is required (min 2 characters).'),
            'model':    (1,  'Model is required.'),
            'year':     (1,  'Year is required.'),
            'fuel':     (1,  'Fuel type is required.'),
            'km':       (1,  'KM driven is required.'),
            'price':    (1,  'Asking price is required.'),
            'adtitle':  (3,  'Ad title is required (min 3 characters).'),
            'desc':     (10, 'Description is required (min 10 characters).'),
            'city':     (2,  'City is required.'),
            'state':    (1,  'State is required.'),
        }
        
        # Condition is also required
        condition = form_data.get('condition', '').strip()
        if not condition:
            errors['condition'] = 'Condition is required.'
        
        for field, (min_len, msg) in required_fields.items():
            val = form_data.get(field, '').strip()
            if len(val) < min_len:
                errors[field] = msg

        # Year range check
        if 'year' not in errors:
            try:
                year = int(form_data.get('year', 0))
                if not (1980 <= year <= 2025):
                    errors['year'] = 'Year must be between 1980 and 2025.'
            except ValueError:
                errors['year'] = 'Year must be a valid number.'

        # KM check – must be valid number
        if 'km' not in errors:
            try:
                int(form_data.get('km', 0))
            except ValueError:
                errors['km'] = 'KM must be a valid number.'

        # Price check – must be valid number
        if 'price' not in errors:
            try:
                float(form_data.get('price', 0))
            except ValueError:
                errors['price'] = 'Price must be a valid number.'

        # Image check – at least one required
        images = request.files.getlist('images')
        valid_images = [f for f in images if f and f.filename and allowed_file(f.filename)]
        if not valid_images:
            errors['images'] = 'Please upload at least one vehicle photo.'
            flash('Please upload at least one vehicle photo.', 'error')

        # ── If no errors, save to database ─────────────────────────────
        if not errors:
            try:
                upload_folder = os.path.join(os.path.dirname(__file__), 'static', 'uploads', 'vehicles')
                os.makedirs(upload_folder, exist_ok=True)

                # Save all images and collect paths
                image_paths = []
                for img_file in valid_images:
                    ext = img_file.filename.rsplit('.', 1)[1].lower()
                    unique_name = f"{uuid.uuid4().hex}.{ext}"
                    save_path = os.path.join(upload_folder, unique_name)
                    img_file.save(save_path)
                    image_paths.append(f"static/uploads/vehicles/{unique_name}")

                # Insert vehicle into database
                cur = get_cursor()
                cur.execute("""
                    INSERT INTO vehicles 
                    (user_id, brand, model, year, fuel_type, mileage_km, `condition`, 
                     orig_price, ask_price, image_path, location, description)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    session['user_id'],
                    form_data['brand'].strip(),
                    form_data['model'].strip(),
                    int(form_data['year']),
                    form_data['fuel'].strip(),
                    int(form_data['km']),
                    form_data['condition'].strip(),
                    float(form_data['price']),
                    float(form_data['price']),  # ask_price same as price initially
                    image_paths[0] if image_paths else None,  # Primary image for backward compatibility
                    f"{form_data['city'].strip()}, {form_data['state'].strip()}",
                    form_data['desc'].strip()
                ))
                mysql.connection.commit()
                
                # Get the inserted vehicle ID
                vehicle_id = cur.lastrowid
                
                # Insert all images into vehicle_images table
                for order_idx, img_path in enumerate(image_paths):
                    is_cover = 1 if order_idx == 0 else 0
                    cur.execute("""
                        INSERT INTO vehicle_images (vehicle_id, image_path, order_index, is_cover_photo)
                        VALUES (%s, %s, %s, %s)
                    """, (vehicle_id, img_path, order_idx, is_cover))
                
                mysql.connection.commit()
                cur.close()

                flash('Your vehicle ad has been posted successfully!', 'success')
                return redirect(url_for('vehicle.upload_success'))

            except Exception as e:
                print(f"Error saving vehicle: {e}")
                errors['general'] = f"Error posting ad: {str(e)}"
                flash(f'Error posting ad: {str(e)}', 'error')

    return render_template(
        'upload_vehicle.html',
        errors=errors,
        form_data=form_data,
    )


@vehicle_bp.route('/upload-vehicle/success')
@login_required
def upload_success():
    """Success page after posting a vehicle ad"""
    return render_template('upload_success.html')
