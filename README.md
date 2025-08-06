# Content Generation Automation System (Python/Flask)

A comprehensive system that automates the conversion of videos and meeting transcripts into blog posts and social media content. Built with Python Flask, Supabase, and Make.com automation.

## 🎯 Dual Flow Support

The system now supports two different workflows:

1. **Video Upload Flow**: Upload video → Cloudinary → Assembly API → OpenAI → Facebook
2. **Meeting ID Flow**: Meeting ID → Supabase → OpenAI → Facebook

Users can choose between uploading a video file or providing a meeting ID to fetch existing transcripts from Supabase.

## 🚀 System Architecture

### Technology Stack

- **Backend**: Python Flask API
- **Database**: Supabase (PostgreSQL)
- **File Storage**: Local storage (cost-effective for large videos)
- **Automation**: Make.com (webhook-triggered workflows)
- **AI Services**: Assembly AI (transcription), OpenAI (content generation)
- **Social Media**: Facebook Graph API

### File Structure

```
MakeAutomation/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── env.example                     # Environment variables template
├── backend/
│   ├── api/
│   │   ├── upload_routes.py       # Video upload endpoints
│   │   └── webhook_routes.py      # Make.com webhook handler
│   ├── config/
│   │   └── supabase_config.py     # Supabase configuration
│   ├── utils/
│   │   └── video_processor.py     # Video processing utilities
│   └── storage/
│       └── videos/                # Local video storage
├── frontend/
│   ├── upload.html                # Video upload interface
│   └── dashboard.html             # Processing status dashboard
├── make-automation/
│   └── scenario.json              # Make.com automation configuration
├── docs/
│   ├── api-docs.md               # API documentation
│   └── setup-guide.md            # Setup instructions
└── scripts/
    ├── setup-database.sql        # Database setup script
    └── deploy.sh                 # Deployment script
```

## 🔄 Complete Workflows

### Video Upload Flow

1. **Video Upload**: User uploads video through web interface
2. **Local Storage**: Video saved to server's local storage (cost-effective)
3. **Database Record**: Meeting and video metadata stored in Supabase
4. **Make.com Trigger**: Webhook triggers automation workflow
5. **Assembly AI**: Video transcribed using Assembly AI API
6. **OpenAI Processing**: Transcript converted to blog content
7. **Facebook Post**: Blog posted to Facebook page via Graph API
8. **Status Updates**: Progress tracked and logged in database

### Meeting ID Flow

1. **Meeting ID Input**: User provides meeting ID from Supabase
2. **Supabase Fetch**: System fetches transcript from Supabase
3. **Database Record**: Meeting record created/updated in local database
4. **Make.com Trigger**: Webhook triggers content generation workflow
5. **OpenAI Processing**: Transcript converted to blog content
6. **Facebook Post**: Blog posted to Facebook page via Graph API
7. **Status Updates**: Progress tracked and logged in database

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.8+
- FFmpeg (for video processing)
- Supabase account
- Make.com account
- API keys (Assembly AI, OpenAI, Facebook)

### Quick Start

1. **Clone and Setup**:

```bash
git clone <repository>
cd MakeAutomation
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Environment Configuration**:

```bash
cp env.example .env
# Edit .env with your API keys and configuration
```

3. **Database Setup**:

```sql
-- Run the SQL script in Supabase SQL Editor
-- See scripts/setup-database.sql
```

4. **Start Application**:

```bash
python app.py
```

5. **Access Application**:

- Upload Interface: http://localhost:3000
- Dashboard: http://localhost:3000/dashboard
- Health Check: http://localhost:3000/health

## 📡 API Endpoints

### Upload Endpoints

- `POST /api/upload/` - Upload video file
- `GET /api/upload/status/<meeting_id>` - Check processing status

### Webhook Endpoints

- `POST /api/webhook/` - Make.com callback handler

### Health & Monitoring

- `GET /health` - Application health check

## 🔒 Security Features

- **Rate Limiting**: Configurable request limits
- **File Validation**: Type, size, and content validation
- **CORS Protection**: Configurable cross-origin policies
- **Input Sanitization**: All inputs validated and sanitized
- **Error Handling**: Comprehensive error management
- **Logging**: Detailed audit trails

## 💰 Cost Optimization

### Hybrid Storage Strategy

- **Videos**: Stored locally on server (no cloud storage costs)
- **Metadata**: Stored in Supabase (minimal database costs)
- **Processing**: On-demand via Make.com (pay per use)

### Estimated Costs

- **Supabase**: ~$5-10/month (metadata only)
- **Assembly AI**: ~$0.25/hour of video
- **OpenAI**: ~$0.02-0.05 per blog post
- **Make.com**: ~$10-20/month (automation)

## 🚀 Production Deployment

### Using Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:3000 app:create_app()
```

### Using PM2 (with Python)

```bash
npm install -g pm2
pm2 start ecosystem.config.js
```

### Nginx Configuration

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 📊 Monitoring & Logging

- **Application Logs**: Structured logging with rotation
- **Health Checks**: Automated health monitoring
- **Error Tracking**: Comprehensive error reporting
- **Performance Metrics**: Request timing and resource usage

## 🔧 Configuration

### Environment Variables

See `env.example` for all available configuration options:

- **Flask Configuration**: Environment, secret key, port
- **Supabase**: Database connection details
- **API Keys**: Assembly AI, OpenAI, Facebook
- **Make.com**: Webhook URLs and secrets
- **Storage**: File paths and size limits
- **Security**: CORS, rate limiting, origins

## 🐛 Troubleshooting

### Common Issues

1. **FFmpeg not found**: Install FFmpeg system-wide
2. **Supabase connection**: Verify URL and API keys
3. **File permissions**: Ensure storage directory is writable
4. **Rate limiting**: Check Make.com webhook limits

### Debug Mode

```bash
export FLASK_ENV=development
python app.py
```

## 📈 Scaling Considerations

- **Horizontal Scaling**: Multiple Flask instances behind load balancer
- **File Storage**: Consider distributed file system for multiple servers
- **Database**: Supabase handles scaling automatically
- **Processing**: Make.com handles workflow scaling

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

For issues and questions:

- Check the troubleshooting section
- Review the setup guide in `docs/setup-guide.md`
- Open an issue on GitHub

---

**Note**: This system is designed for cost-effective processing of large video files while maintaining full automation capabilities through Make.com integration.
