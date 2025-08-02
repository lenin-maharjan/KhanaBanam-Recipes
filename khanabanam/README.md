# KhanaBanam - Mood-Based Recipe App

A Django-based web application that recommends recipes based on your current mood. Cook delicious meals that match how you're feeling!

## 🍳 Features

- **Mood-Based Recipe Recommendations**: Get recipe suggestions based on your current mood
- **Recipe Management**: Browse, search, and filter recipes by various criteria
- **User Profiles**: Track cooking experience, preferences, and dietary restrictions
- **Music Integration**: Listen to curated playlists while cooking
- **Mood Tracking**: Monitor your mood patterns over time
- **Favorites & History**: Save favorite recipes and track cooking history
- **Spoonacular Integration**: Fetch recipes from the Spoonacular API

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip
- Virtual environment (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd KhanaBanam/khanabanam
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the `khanabanam` directory:
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   SPOONACULAR_API_KEY=your-spoonacular-api-key
   ```

5. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Load initial data**
   ```bash
   python manage.py sync_mood_recipes --api-key YOUR_API_KEY --all-moods --count 5
   ```

8. **Run the development server**
   ```bash
   python manage.py runserver
   ```

9. **Access the application**
   - Main app: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/
   - API documentation: http://127.0.0.1:8000/api/

## 📁 Project Structure

```
khanabanam/
├── khanabanam_project/     # Django project settings
├── recipes/               # Recipe management app
│   ├── management/        # Management commands
│   ├── models.py         # Recipe models
│   ├── api_views.py      # API views
│   └── serializers.py    # API serializers
├── users/                # User management app
├── mood/                 # Mood tracking app
├── music/                # Music integration app
├── static/               # Static files (CSS, JS)
├── templates/            # HTML templates
├── logs/                 # Application logs
└── manage.py            # Django management script
```

## 🔧 Management Commands

### Sync Recipes from Spoonacular

```bash
# Sync recipes for a specific mood
python manage.py sync_mood_recipes --api-key YOUR_API_KEY --mood happy --count 20

# Sync recipes for all moods
python manage.py sync_mood_recipes --api-key YOUR_API_KEY --all-moods --count 10

# Sync general recipes
python manage.py sync_recipes --api-key YOUR_API_KEY --count 50
```

## 🎯 API Endpoints

### Recipes
- `GET /api/recipes/recipes/` - List all recipes
- `GET /api/recipes/recipes/{id}/` - Get recipe details
- `POST /api/recipes/recipes/` - Create new recipe
- `GET /api/recipes/recipes/mood/?mood=happy` - Filter by mood
- `GET /api/recipes/recipes/cooktime/?max=30` - Filter by cook time

### Users
- `POST /api/users/register/` - User registration
- `POST /api/users/login/` - User login
- `GET /api/users/profile/` - User profile

### Mood
- `GET /api/mood/moods/` - List user moods
- `POST /api/mood/moods/` - Create mood entry

### Music
- `GET /api/music/tracks/` - List music tracks
- `GET /api/music/playlists/` - List playlists

## 🎨 Frontend

The application includes a modern, responsive frontend with:

- **Recipe Cards**: Beautiful, interactive recipe displays
- **Mood Selection**: Easy mood-based filtering
- **Search & Filters**: Advanced recipe search functionality
- **Responsive Design**: Works on all device sizes

### Frontend Files
- `static/css/recipe-cards.css` - Recipe card styling
- `static/js/config.js` - API configuration
- `static/js/recipe-display.js` - Recipe display functionality

## 🗄️ Database Models

### Core Models
- **Recipe**: Main recipe information
- **MoodCategory**: Recipe mood categories
- **UserProfile**: Extended user information
- **Mood**: User mood tracking
- **MusicTrack**: Music library

### Relationship Models
- **FavoriteRecipe**: User recipe favorites
- **CookedRecipeHistory**: Cooking history tracking
- **UserMusicPreference**: Music preferences
- **MusicPlaylist**: User playlists

## 🔒 Security

- JWT authentication for API access
- CORS configuration for cross-origin requests
- Input validation and sanitization
- Rate limiting on API endpoints
- Secure password handling

## 🧪 Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test recipes
python manage.py test users
python manage.py test mood
python manage.py test music
```

## 📊 Monitoring

- Application logging to `logs/django.log`
- API usage tracking
- Performance monitoring
- Error tracking and reporting

## 🚀 Deployment

### Production Settings

1. Set `DEBUG=False` in environment variables
2. Configure production database (PostgreSQL recommended)
3. Set up static file serving
4. Configure HTTPS
5. Set up proper logging
6. Configure email settings

### Environment Variables

```env
# Production settings
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=postgresql://user:password@localhost/dbname
SPOONACULAR_API_KEY=your-api-key
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the documentation
- Review the API collection in `POSTMAN_COLLECTION.json`
- Open an issue on GitHub

## 🔗 External Dependencies

- **Spoonacular API**: Recipe data and images
- **Bootstrap**: Frontend framework
- **Font Awesome**: Icons
- **Django REST Framework**: API framework
- **JWT**: Authentication

---

**Happy Cooking! 🍳✨** 