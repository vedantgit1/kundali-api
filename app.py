import os
from flask import Flask, request, jsonify
from flask_cors import CORS  # Allows WordPress to access API
from astropy.time import Time
from astropy.coordinates import get_sun, get_body
from astropy import units as u

app = Flask(__name__)
_allowed_origins = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "").split(",") if o.strip()]
CORS(app, origins=_allowed_origins if _allowed_origins else [])  # Set ALLOWED_ORIGINS env var in production

@app.route('/')
def home():
    return "Flask API is running! Use /generate_kundali to get results."

# Define the route for the API to generate Kundali (astrological chart)
@app.route('/generate_kundali', methods=['POST'])
def generate_kundali():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({'error': 'Invalid JSON format'}), 400

    # Get birth details from the request data
    birth_date = data.get('birth_date')
    birth_time = data.get('birth_time')
    birth_place = data.get('birth_place')

    # Check if all required data is provided
    if not birth_date or not birth_time or not birth_place:
        return jsonify({'error': 'Missing birth data'}), 400

    # Call the function to calculate the Kundali (planetary positions, zodiac sign)
    kundali_data = calculate_kundali(birth_date, birth_time, birth_place)
    
    # Return the Kundali data as a JSON response
    return jsonify(kundali_data)

def calculate_kundali(birth_date, birth_time, birth_place):
    # Convert birth_date and birth_time to a Time object in astropy
    time = Time(f'{birth_date} {birth_time}')

    # Calculate planetary positions (for simplicity, Sun and Moon here)
    sun_pos = get_sun(time)
    moon_pos = get_body('moon', time)  # Get the Moon's position using get_body

    # Calculate the Zodiac sign based on Sun's position (you should refine this logic)
    zodiac_sign = calculate_zodiac_sign(sun_pos)

    # Return the Kundali data (birth details and planetary positions)
    return {
        'birth_date': birth_date,
        'birth_time': birth_time,
        'birth_place': birth_place,
        'zodiac_sign': zodiac_sign,
        'planetary_positions': {
            'sun': f'{sun_pos.to_string()}',
            'moon': f'{moon_pos.to_string()}'
        }
    }

def calculate_zodiac_sign(sun_position):
    # Convert Sun's position into degrees
    sun_longitude = sun_position.lon.deg  # Get Sun's longitude in degrees
    
    # Vedic Zodiac signs based on 30 degrees for each sign
    zodiac_signs = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']
    sign_index = int(sun_longitude // 30)  # Each sign covers 30 degrees
    return zodiac_signs[sign_index]

if __name__ == '__main__':
    # Use port 10000 (Render requires a specific port)
    app.run(host='0.0.0.0', port=10000, debug=True)
