"""
Upload Service for Video-to-Blog Automation System

This module handles all video upload operations including:
- File validation and processing
- Database record creation
- Webhook triggering
- Error handling

Input Types:
- video: File upload (multipart/form-data)
- meeting_title: String (optional)
- meeting_date: String (optional)
- organization_id: String (optional)

Output Types:
- success: Boolean
- message: String
- meeting_id: String
- video_id: String
- processing_status: String

Author: Your Name
Date: 2024
"""

from flask import request, jsonify
import os
import uuid
import logging
from datetime import datetime
import asyncio
import requests
from typing import Dict, Any, Tuple

from db import get_db_client
from .video_processor import VideoProcessor
from .validation_service import ValidationService
from .file_manager import FileManager
from .cloudinary_service import CloudinaryService

logger = logging.getLogger(__name__)

class UploadService:
    """Service class for handling video uploads"""
    
    def __init__(self):
        """Initialize upload service with dependencies"""
        self.video_processor = VideoProcessor()
        self.validation_service = ValidationService()
        self.file_manager = FileManager()
        self.db_client = get_db_client()
        self.cloudinary_service = CloudinaryService()
    
    def handle_video_upload(self, request_obj: request) -> Tuple[Dict[str, Any], int]:
        """
        Handle video file upload
        
        Args:
            request_obj: Flask request object containing file and form data
            
        Returns:
            Tuple[Dict[str, Any], int]: Response data and HTTP status code
            
        Raises:
            ValueError: If file validation fails
            Exception: If upload processing fails
        """
        try:
            # Validate request
            validation_result = self._validate_upload_request(request_obj)
            if not validation_result['is_valid']:
                return jsonify({'error': validation_result['error']}), 400
            
            # Process file upload
            file_data = self._process_file_upload(request_obj)
            
            # Create database records
            meeting_data, video_data = self._create_database_records(file_data, request_obj)
            
            # Trigger automation webhook
            self._trigger_webhook(meeting_data, video_data, file_data)
            
            # Update processing status
            self._update_processing_status(video_data['id'], 'processing')
            
            # Log processing step
            self._log_processing_step(meeting_data['id'], 'upload', 'completed', {
                'file_size': file_data['file_size'],
                'duration': file_data['duration']
            })
            
            return jsonify({
                'success': True,
                'message': 'Video uploaded successfully',
                'meeting_id': meeting_data['id'],
                'video_id': video_data['id'],
                'processing_status': 'processing'
            }), 200
            
        except Exception as e:
            logger.error(f"Upload processing error: {str(e)}")
            return jsonify({'error': 'Upload failed'}), 500
    
    def _validate_upload_request(self, request_obj: request) -> Dict[str, Any]:
        """
        Validate upload request
        
        Args:
            request_obj: Flask request object
            
        Returns:
            Dict[str, Any]: Validation result with 'is_valid' and 'error' keys
        """
        # Check if file is present
        if 'video' not in request_obj.files:
            return {'is_valid': False, 'error': 'No video file provided'}
        
        file = request_obj.files['video']
        
        # Check if file was selected
        if file.filename == '':
            return {'is_valid': False, 'error': 'No file selected'}
        
        # Validate file extension
        if not self.validation_service.is_valid_video_file(file.filename):
            return {
                'is_valid': False,
                'error': 'Invalid file type. Allowed: mp4, avi, mov, mkv, wmv, flv, webm'
            }
        
        return {'is_valid': True}
    
    def _process_file_upload(self, request_obj: request) -> Dict[str, Any]:
        """
        Process file upload and save to storage
        
        Args:
            request_obj: Flask request object
            
        Returns:
            Dict[str, Any]: File data including path, size, duration, etc.
        """
        file = request_obj.files['video']
        
        # Create unique filename
        file_extension = file.filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        
        # Save file to storage
        file_path = self.file_manager.save_video_file(file, unique_filename)
        
        # Validate video file
        validation_result = self.video_processor.validate_video_file(file_path)
        if not validation_result['is_valid']:
            # Clean up invalid file
            self.file_manager.delete_file(file_path)
            raise ValueError(validation_result['error'])
        
        return {
            'file_path': file_path,
            'filename': unique_filename,
            'original_filename': file.filename,
            'file_size': validation_result['file_size'],
            'duration': validation_result.get('duration'),
            'resolution': validation_result.get('resolution')
        }
    
    def _create_database_records(self, file_data: Dict[str, Any], request_obj: request) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Create meeting and video records in database
        
        Args:
            file_data: File information dictionary
            request_obj: Flask request object
            
        Returns:
            Tuple[Dict[str, Any], Dict[str, Any]]: Meeting and video data
        """
        # Get form data
        meeting_title = request_obj.form.get('meeting_title', 'Untitled Meeting')
        meeting_date = request_obj.form.get('meeting_date', datetime.now().isoformat())
        organization_id = request_obj.form.get('organization_id', 'default')
        
        # Create meeting record
        meeting_data = {
            'id': str(uuid.uuid4()),
            'title': meeting_title,
            'meeting_date': meeting_date,
            'organization_id': organization_id,
            'transcription_status': 'pending',
            'created_at': datetime.now().isoformat()
        }
        
        # Create video file record
        video_data = {
            'id': str(uuid.uuid4()),
            'meeting_id': meeting_data['id'],
            'file_name': file_data['filename'],  # Changed from 'filename' to 'file_name'
            'original_filename': file_data['original_filename'],
            'file_path': file_data['file_path'],
            'file_size': file_data['file_size'],
            'duration': file_data['duration'],
            'processing_status': 'pending',
            'created_at': datetime.now().isoformat()
        }
        
        # Store in database
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            meeting = loop.run_until_complete(self._create_meeting_record(meeting_data))
            video_file = loop.run_until_complete(self._create_video_record(video_data))
        finally:
            loop.close()
        
        return meeting, video_file
    
    async def _create_meeting_record(self, meeting_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create meeting record in database"""
        try:
            response = self.db_client.table('meetings').insert(meeting_data).execute()
            if response.data:
                logger.info(f"Created meeting: {response.data[0]['id']}")
                return response.data[0]
            else:
                raise Exception("Failed to create meeting")
        except Exception as e:
            logger.error(f"Error creating meeting: {str(e)}")
            raise
    
    async def _create_video_record(self, video_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create video record in database"""
        try:
            response = self.db_client.table('video_files').insert(video_data).execute()
            if response.data:
                logger.info(f"Created video record: {response.data[0]['id']}")
                return response.data[0]
            else:
                raise Exception("Failed to create video record")
        except Exception as e:
            logger.error(f"Error creating video record: {str(e)}")
            raise
    
    def _trigger_webhook(self, meeting_data: Dict[str, Any], video_data: Dict[str, Any], file_data: Dict[str, Any]) -> None:
        """Trigger Make.com webhook for automation"""
        try:
            # Upload video to Cloudinary first
            cloudinary_public_id = f"{meeting_data['id']}_{file_data['filename']}"
            cloudinary_result = self.cloudinary_service.upload_video(
                file_data['file_path'], 
                cloudinary_public_id
            )
            
            if not cloudinary_result['success']:
                logger.error(f"Cloudinary upload failed: {cloudinary_result.get('error')}")
                # Fallback to local URL
                base_url = os.getenv('BASE_URL', 'http://localhost:3000')
                video_url = f"{base_url}/api/videos/{video_data['id']}/file"
            else:
                video_url = cloudinary_result['cloudinary_url']
                logger.info(f"Video uploaded to Cloudinary: {cloudinary_result['cloudinary_id']}")
            
            webhook_data = {
                'meeting_id': meeting_data['id'],
                'video_id': video_data['id'],
                'video_url': video_url,  # Cloudinary URL for Assembly AI
                'file_path': file_data['file_path'],
                'filename': file_data['filename'],
                'meeting_title': meeting_data['title'],
                'organization_id': meeting_data['organization_id'],
                'cloudinary_id': cloudinary_result.get('cloudinary_id'),
                'cloudinary_url': cloudinary_result.get('cloudinary_url')
            }
            
            webhook_response = requests.post(
                os.getenv('MAKE_WEBHOOK_URL'),
                json=webhook_data,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if webhook_response.status_code != 200:
                logger.warning(f"Webhook call failed: {webhook_response.status_code}")
            else:
                logger.info("Webhook triggered successfully")
                
        except Exception as e:
            logger.error(f"Error triggering webhook: {str(e)}")
            # Don't raise exception - webhook failure shouldn't fail upload
    
    async def _update_processing_status(self, video_id: str, status: str) -> None:
        """Update video processing status"""
        try:
            update_data = {'processing_status': status}
            response = self.db_client.table('video_files').update(update_data).eq('id', video_id).execute()
            if response.data:
                logger.info(f"Updated video processing status: {video_id} -> {status}")
            else:
                logger.warning(f"Failed to update video processing status: {video_id}")
        except Exception as e:
            logger.error(f"Error updating processing status: {str(e)}")
    
    async def _log_processing_step(self, meeting_id: str, step: str, status: str, details: Dict[str, Any] = None) -> None:
        """Log processing step"""
        try:
            log_data = {
                'meeting_id': meeting_id,
                'step': step,
                'status': status,
                'details': details or {},
                'created_at': datetime.now().isoformat()
            }
            response = self.db_client.table('processing_logs').insert(log_data).execute()
            if response.data:
                logger.info(f"Logged processing step: {meeting_id} - {step} - {status}")
        except Exception as e:
            logger.error(f"Error logging processing step: {str(e)}") 