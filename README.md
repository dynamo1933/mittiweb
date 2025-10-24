# MittiWeb

A modern, responsive website for promoting affordable web development services specifically designed for small businesses in Bihar, India. The website emphasizes social impact by donating 10% of profits to Bihar's development.

## 🌟 Features

- **Responsive Design**: Mobile-first approach with Tailwind CSS
- **Modern UI/UX**: Clean, professional design with smooth animations
- **Interactive Elements**: Form handling, template previews, and smooth scrolling
- **Social Impact Focus**: Highlights 10% profit donation to Bihar development
- **WhatsApp Integration**: Direct contact via WhatsApp for better accessibility
- **SEO Optimized**: Semantic HTML structure for better search visibility
- **Flask Backend**: Full backend with SQLite database for contact form submissions
- **Live Preview**: Interactive template previews for different business types
- **Admin Panel**: Manage contact submissions and track customer inquiries

## 🚀 Quick Start

### Option 1: Windows (Easy)
1. **Double-click** `start.bat` to automatically set up and run the application
2. **Visit** http://localhost:5000 in your browser
3. **Admin panel** available at http://localhost:5000/admin

### Option 2: Manual Setup
1. **Install Python** (3.7 or higher) from https://python.org
2. **Install dependencies**: `pip install -r requirements.txt`
3. **Run the application**: `python app.py`
4. **Visit** http://localhost:5000 in your browser

## 📁 Project Structure

```
bihar_online/
├── app.py              # Flask application
├── requirements.txt    # Python dependencies
├── start.bat          # Windows startup script
├── test_app.py        # Test script
├── static/            # Static files
│   ├── styles.css     # Custom CSS styles
│   └── script.js      # JavaScript functionality
├── templates/         # HTML templates
│   ├── index.html     # Main website
│   ├── admin.html     # Admin panel
│   └── previews/      # Template previews
│       ├── restaurant.html
│       ├── salon.html
│       └── grocery.html
├── instance/          # Database files
│   └── bihar_websites.db
└── README.md          # This file
```

## 🎨 Customization

### Colors
The website uses a green color scheme representing growth and Bihar's agricultural heritage:
- Primary: `#10b981` (Green-500)
- Secondary: `#059669` (Green-600)
- Accent: `#ecfdf5` (Green-50)

### Content Updates
1. **Company Information**: Update contact details in `index.html`
2. **Pricing**: Modify pricing plans in the pricing section
3. **Templates**: Replace template images and descriptions
4. **WhatsApp Number**: Update the WhatsApp link with your number

### Styling
- Modify `styles.css` for custom styling
- The website uses Tailwind CSS via CDN for rapid development
- Custom animations and hover effects are defined in the CSS file

## 📱 Responsive Breakpoints

- **Mobile**: < 640px
- **Tablet**: 640px - 1024px
- **Desktop**: > 1024px

## 🔧 Technical Details

### Backend
- **Flask**: Python web framework
- **SQLAlchemy**: Database ORM
- **SQLite**: Lightweight database for contact submissions

### Frontend
- **Tailwind CSS**: Via CDN (no local installation needed)
- **Vanilla JavaScript**: No frameworks required
- **HTML5**: Semantic markup structure

### Browser Support
- Chrome 60+
- Firefox 60+
- Safari 12+
- Edge 79+

### Performance
- Optimized images from Unsplash
- Minimal JavaScript footprint
- CSS animations for smooth interactions
- Lazy loading for better performance

## 📞 Contact Integration

The contact form integrates with both database storage and WhatsApp:
- **Database Storage**: All submissions saved to SQLite database
- **WhatsApp Integration**: Automatic WhatsApp message generation
- **Form Validation**: Ensures data quality and Indian phone number format
- **Admin Panel**: View and manage all contact submissions
- **Status Tracking**: Mark submissions as new, contacted, or closed

## 🌱 Social Impact

The website prominently features the company's commitment to Bihar's development:
- 10% profit donation highlighted throughout
- Social impact section explaining the initiative
- Visual indicators (🌱) for social responsibility
- Trust-building through transparency

## 🚀 Deployment

### Option 1: Cloud Hosting (Recommended)
Deploy to cloud platforms that support Python:
- **Heroku**: Easy deployment with git
- **PythonAnywhere**: Free tier available
- **Railway**: Modern deployment platform
- **DigitalOcean App Platform**: Scalable hosting

### Option 2: VPS/Server
Deploy to any VPS or server with Python support:
- Install Python 3.7+
- Install dependencies: `pip install -r requirements.txt`
- Run with: `python app.py` or use a WSGI server like Gunicorn

### Option 3: Local Development
Run locally for testing and development:
- Use the provided `start.bat` (Windows) or run `python app.py`
- Access at http://localhost:5000

## 📈 SEO Features

- Semantic HTML structure
- Meta tags for social sharing
- Alt text for images
- Proper heading hierarchy
- Mobile-friendly design
- Fast loading times

## 🛠️ Future Enhancements

Potential improvements for the website:
- [ ] Backend integration for form submissions
- [ ] Admin panel for content management
- [ ] Blog section for SEO content
- [ ] Customer testimonials section
- [ ] Portfolio gallery
- [ ] Multi-language support (Hindi/English)
- [ ] Analytics integration
- [ ] A/B testing capabilities

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For support or questions about this website template, please contact:
- WhatsApp: +91-8279354839
- Email: [Your Email Here]

---

**Made with ❤️ for Bihar's digital growth**
