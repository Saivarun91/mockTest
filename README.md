# Mock Test Platform

A comprehensive online examination platform built with Django (backend) and Next.js (frontend) with MongoDB database and Razorpay payment integration.

## Features

### Student Features
- 📚 Browse and enroll in courses
- 💳 Secure payment processing with Razorpay
- 📝 Take dynamic mock tests with randomized questions
- 📊 View test results and performance analytics
- 🎯 Track progress across enrolled courses

### Admin Features
- 👨‍💼 Complete admin dashboard with statistics
- 📚 Course management (add, edit, delete)
- ❓ Question management with bulk CSV upload
- 👥 Student management and progress tracking
- 📊 View enrollment analytics and revenue

## Tech Stack

### Backend
- **Django** - Python web framework
- **MongoDB** - NoSQL database with MongoEngine ODM
- **Django REST Framework** - API development
- **JWT** - Authentication and authorization
- **Razorpay** - Payment gateway integration

### Frontend
- **Next.js 14** - React framework with App Router
- **Tailwind CSS** - Utility-first CSS framework
- **Axios** - HTTP client for API calls
- **React Hooks** - State management

## Project Structure

```
exam-platform/
├── backend/                 # Django backend
│   ├── core/               # Django settings and configuration
│   ├── users/              # User authentication and management
│   ├── courses/            # Course management
│   ├── exams/              # Test and question management
│   ├── payments/           # Payment and enrollment handling
│   └── common/             # Shared models and utilities
├── frontend/               # Next.js frontend
│   ├── src/app/            # App router pages
│   │   ├── admin/          # Admin panel pages
│   │   ├── my_profile/     # Student dashboard pages
│   │   └── auth/           # Authentication pages
│   └── src/components/     # Reusable components
```

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- MongoDB
- Razorpay account (for payments)

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd exam-platform/backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   Create a `.env` file in the backend directory:
   ```env
   SECRET_KEY=your_django_secret_key
   MONGO_URI=your_mongodb_connection_string
   RAZORPAY_KEY_ID=your_razorpay_test_key_id
   RAZORPAY_KEY_SECRET=your_razorpay_test_key_secret
   RAZORPAY_WEBHOOK_SECRET=your_razorpay_webhook_secret
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Start the server**
   ```bash
   python manage.py runserver
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd ../frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment variables**
   Create a `.env.local` file:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   NEXT_PUBLIC_RAZORPAY_KEY_ID=your_razorpay_test_key_id
   ```

4. **Start the development server**
   ```bash
   npm run dev
   ```

## API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `GET /api/auth/profile/` - Get user profile

### Courses
- `GET /api/courses/` - Get all courses
- `GET /api/courses/{id}/` - Get course details
- `POST /api/courses/create/` - Create course (admin)
- `PUT /api/courses/update/{slug}/` - Update course (admin)
- `DELETE /api/courses/delete/{slug}/` - Delete course (admin)

### Payments
- `POST /api/bookings/create-order/` - Create payment order
- `POST /api/bookings/verify/` - Verify payment
- `GET /api/bookings/enrollments/` - Get user enrollments

### Tests
- `POST /api/exams/start/{exam_id}/` - Start test
- `POST /api/exams/submit/{test_attempt_id}/` - Submit test
- `GET /api/exams/results/` - Get test results

### Admin
- `GET /api/courses/admin/stats/` - Admin dashboard stats
- `GET /api/courses/admin/students/` - Get all students
- `GET /api/exams/questions/` - Get all questions

## Usage

### For Students
1. Register/Login at `/auth/login`
2. Browse available courses
3. Enroll in courses using Razorpay
4. Take mock tests from enrolled courses
5. View results and track progress

### For Admins
1. Login with admin credentials
2. Access admin dashboard at `/admin/dashboard`
3. Manage courses, questions, and students
4. View analytics and enrollment data

## Development

### Adding New Features
1. Create backend API endpoints in appropriate Django apps
2. Add frontend pages/components in Next.js
3. Update routing and navigation
4. Test thoroughly with different user roles

### Database Models
- **User**: Student and admin user management
- **Course**: Course information and metadata
- **Question**: Individual test questions
- **Exam**: Test configuration and settings
- **TestAttempt**: Student test attempts and results
- **Payment**: Payment records and transactions
- **Enrollment**: Student course enrollments

## Deployment

### Backend Deployment
1. Set up production database (MongoDB Atlas)
2. Configure production environment variables
3. Set up web server (Gunicorn + Nginx)
4. Configure SSL certificates

### Frontend Deployment
1. Build the application: `npm run build`
2. Deploy to Vercel, Netlify, or similar
3. Configure environment variables
4. Set up custom domain

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions, please open an issue in the repository. 