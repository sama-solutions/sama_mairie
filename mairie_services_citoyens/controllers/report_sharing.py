# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class ReportSharing(http.Controller):
    """Export et partage de rapports pour SAMA MAIRIE
    
    Task 74: Export et partage de rapports
    - Export multi-format (PDF, Excel, CSV, PowerPoint)
    - Partage sécurisé avec contrôle d'accès
    - Planification d'envois automatiques
    - Collaboration et commentaires sur rapports
    - Historique et versioning des rapports
    """

    @http.route('/admin/reports/sharing', type='http', auth='user', website=True)
    def reports_sharing_center(self, **kw):
        """Centre de partage des rapports"""
        
        if not self._is_report_user():
            return request.redirect('/web/login?error=access_denied')
        
        user = self._get_current_user()
        
        # Récupérer les rapports partagés
        shared_reports = self._get_shared_reports(user)
        
        # Récupérer les rapports partagés avec l'utilisateur
        received_reports = self._get_received_reports(user)
        
        # Récupérer les groupes de partage
        sharing_groups = self._get_sharing_groups(user)
        
        # Récupérer les statistiques de partage
        sharing_stats = self._get_sharing_statistics(user)
        
        values = {
            'user': user,
            'shared_reports': shared_reports,
            'received_reports': received_reports,
            'sharing_groups': sharing_groups,
            'sharing_stats': sharing_stats,
            'page_name': 'reports_sharing',
            'page_title': 'Partage de Rapports'
        }
        
        return request.render("mairie_services_citoyens.reports_sharing", values)

    @http.route('/admin/reports/export/<int:report_id>', type='http', auth='user', website=True)
    def export_report_interface(self, report_id, **kw):
        """Interface d'export d'un rapport"""
        
        if not self._is_report_user():
            return request.redirect('/web/login?error=access_denied')
        
        user = self._get_current_user()
        
        # Récupérer le rapport
        report = self._get_report_by_id(report_id)
        
        if not report:
            return request.redirect('/admin/reports/sharing?error=report_not_found')
        
        # Vérifier les permissions
        if not self._can_export_report(user, report):
            return request.redirect('/admin/reports/sharing?error=access_denied')
        
        # Récupérer les formats d'export disponibles
        export_formats = self._get_export_formats(report)
        
        # Récupérer les options d'export
        export_options = self._get_export_options(report)
        
        values = {
            'user': user,
            'report': report,
            'export_formats': export_formats,
            'export_options': export_options,
            'page_name': 'export_report',
            'page_title': f'Export: {report.get("title", "Rapport")}'
        }
        
        return request.render("mairie_services_citoyens.export_report", values)

    @http.route('/api/reports/export', type='json', auth='user', methods=['POST'], csrf=False)
    def export_report_api(self, **kwargs):
        """API pour exporter un rapport"""
        try:
            if not self._is_report_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            user = self._get_current_user()
            export_config = {
                'report_id': kwargs.get('report_id'),
                'format': kwargs.get('format', 'pdf'),
                'options': kwargs.get('options', {}),
                'include_data': kwargs.get('include_data', True),
                'include_charts': kwargs.get('include_charts', True),
                'quality': kwargs.get('quality', 'high'),
                'password_protect': kwargs.get('password_protect', False),
                'watermark': kwargs.get('watermark', False)
            }
            
            # Valider la configuration d'export
            validation_result = self._validate_export_config(export_config)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': 'INVALID_CONFIG',
                    'message': validation_result['message']
                }
            
            # Exporter le rapport
            export_result = self._export_report(user, export_config)
            
            if export_result['success']:
                return {
                    'success': True,
                    'data': {
                        'export_id': export_result['export_id'],
                        'download_url': export_result['download_url'],
                        'file_name': export_result['file_name'],
                        'file_size': export_result['file_size'],
                        'expires_at': export_result['expires_at']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'EXPORT_FAILED',
                    'message': export_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur export rapport: {str(e)}")
            return {
                'success': False,
                'error': 'EXPORT_ERROR',
                'message': 'Erreur lors de l\'export'
            }

    @http.route('/api/reports/share', type='json', auth='user', methods=['POST'], csrf=False)
    def share_report_api(self, **kwargs):
        """API pour partager un rapport"""
        try:
            if not self._is_report_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            user = self._get_current_user()
            sharing_config = {
                'report_id': kwargs.get('report_id'),
                'recipients': kwargs.get('recipients', []),
                'sharing_type': kwargs.get('sharing_type', 'view'),  # view, download, edit
                'access_level': kwargs.get('access_level', 'read'),
                'expiry_date': kwargs.get('expiry_date'),
                'message': kwargs.get('message', ''),
                'notify_recipients': kwargs.get('notify_recipients', True),
                'allow_resharing': kwargs.get('allow_resharing', False),
                'require_login': kwargs.get('require_login', True)
            }
            
            # Valider la configuration de partage
            validation_result = self._validate_sharing_config(sharing_config)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': 'INVALID_CONFIG',
                    'message': validation_result['message']
                }
            
            # Partager le rapport
            sharing_result = self._share_report(user, sharing_config)
            
            if sharing_result['success']:
                return {
                    'success': True,
                    'data': {
                        'sharing_id': sharing_result['sharing_id'],
                        'shared_with': sharing_result['shared_with'],
                        'access_links': sharing_result['access_links'],
                        'notifications_sent': sharing_result['notifications_sent']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'SHARING_FAILED',
                    'message': sharing_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur partage rapport: {str(e)}")
            return {
                'success': False,
                'error': 'SHARING_ERROR',
                'message': 'Erreur lors du partage'
            }

    @http.route('/api/reports/schedule-sharing', type='json', auth='user', methods=['POST'], csrf=False)
    def schedule_report_sharing(self, **kwargs):
        """API pour planifier le partage automatique d'un rapport"""
        try:
            if not self._is_report_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            user = self._get_current_user()
            schedule_config = {
                'report_id': kwargs.get('report_id'),
                'recipients': kwargs.get('recipients', []),
                'schedule_type': kwargs.get('schedule_type', 'weekly'),  # daily, weekly, monthly
                'schedule_time': kwargs.get('schedule_time', '09:00'),
                'schedule_day': kwargs.get('schedule_day'),  # Pour weekly/monthly
                'export_format': kwargs.get('export_format', 'pdf'),
                'active': kwargs.get('active', True),
                'start_date': kwargs.get('start_date'),
                'end_date': kwargs.get('end_date'),
                'subject_template': kwargs.get('subject_template', ''),
                'message_template': kwargs.get('message_template', '')
            }
            
            # Créer la planification
            schedule_result = self._create_sharing_schedule(user, schedule_config)
            
            if schedule_result['success']:
                return {
                    'success': True,
                    'data': {
                        'schedule_id': schedule_result['schedule_id'],
                        'next_execution': schedule_result['next_execution'],
                        'recipients_count': len(schedule_config['recipients'])
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'SCHEDULE_FAILED',
                    'message': schedule_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur planification partage: {str(e)}")
            return {
                'success': False,
                'error': 'SCHEDULE_ERROR',
                'message': 'Erreur lors de la planification'
            }

    @http.route('/api/reports/collaboration/comment', type='json', auth='user', methods=['POST'], csrf=False)
    def add_report_comment(self, **kwargs):
        """API pour ajouter un commentaire sur un rapport"""
        try:
            if not self._is_report_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            user = self._get_current_user()
            comment_data = {
                'report_id': kwargs.get('report_id'),
                'comment_text': kwargs.get('comment_text', ''),
                'section': kwargs.get('section', ''),  # Section du rapport
                'parent_comment_id': kwargs.get('parent_comment_id'),  # Pour les réponses
                'is_private': kwargs.get('is_private', False),
                'mentions': kwargs.get('mentions', [])  # Utilisateurs mentionnés
            }
            
            # Ajouter le commentaire
            comment_result = self._add_report_comment(user, comment_data)
            
            if comment_result['success']:
                return {
                    'success': True,
                    'data': {
                        'comment_id': comment_result['comment_id'],
                        'created_at': comment_result['created_at'],
                        'notifications_sent': comment_result['notifications_sent']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': 'COMMENT_FAILED',
                    'message': comment_result['message']
                }
                
        except Exception as e:
            _logger.error(f"Erreur ajout commentaire: {str(e)}")
            return {
                'success': False,
                'error': 'COMMENT_ERROR',
                'message': 'Erreur lors de l\'ajout du commentaire'
            }

    @http.route('/api/reports/versions', type='json', auth='user', methods=['GET'], csrf=False)
    def get_report_versions(self, **kwargs):
        """API pour récupérer les versions d'un rapport"""
        try:
            if not self._is_report_user():
                return {
                    'success': False,
                    'error': 'ACCESS_DENIED',
                    'message': 'Accès non autorisé'
                }
            
            report_id = kwargs.get('report_id')
            
            if not report_id:
                return {
                    'success': False,
                    'error': 'MISSING_REPORT_ID',
                    'message': 'ID de rapport manquant'
                }
            
            # Récupérer les versions
            versions = self._get_report_versions(report_id)
            
            return {
                'success': True,
                'data': {
                    'report_id': report_id,
                    'versions': versions,
                    'current_version': self._get_current_version(report_id)
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération versions: {str(e)}")
            return {
                'success': False,
                'error': 'VERSIONS_ERROR',
                'message': 'Erreur lors de la récupération des versions'
            }

    @http.route('/shared/report/<string:share_token>', type='http', auth='public', website=True)
    def view_shared_report(self, share_token, **kw):
        """Vue d'un rapport partagé via token"""
        
        # Valider le token de partage
        sharing_info = self._validate_share_token(share_token)
        
        if not sharing_info:
            return request.render("mairie_services_citoyens.share_error", {
                'error': 'Token de partage invalide ou expiré'
            })
        
        # Vérifier les permissions d'accès
        if not self._can_access_shared_report(sharing_info, request.env.user):
            return request.render("mairie_services_citoyens.share_error", {
                'error': 'Accès non autorisé à ce rapport'
            })
        
        # Récupérer le rapport
        report = self._get_report_by_id(sharing_info['report_id'])
        
        if not report:
            return request.render("mairie_services_citoyens.share_error", {
                'error': 'Rapport non trouvé'
            })
        
        # Enregistrer l'accès
        self._log_shared_report_access(sharing_info, request.env.user)
        
        values = {
            'report': report,
            'sharing_info': sharing_info,
            'can_download': sharing_info.get('sharing_type') in ['download', 'edit'],
            'can_comment': sharing_info.get('sharing_type') == 'edit',
            'page_name': 'shared_report',
            'page_title': f'Rapport Partagé: {report.get("title", "")}'
        }
        
        return request.render("mairie_services_citoyens.shared_report_view", values)

    # ========== MÉTHODES D'EXPORT ==========

    def _export_report(self, user, export_config):
        """Exporte un rapport selon la configuration"""
        try:
            export_id = f"export_{datetime.now().timestamp()}"
            report_id = export_config['report_id']
            format_type = export_config['format']
            
            # Récupérer le rapport
            report = self._get_report_by_id(report_id)
            if not report:
                return {
                    'success': False,
                    'message': 'Rapport non trouvé'
                }
            
            # Vérifier les permissions
            if not self._can_export_report(user, report):
                return {
                    'success': False,
                    'message': 'Permissions insuffisantes pour exporter ce rapport'
                }
            
            # Générer l'export selon le format
            if format_type == 'pdf':
                export_result = self._export_to_pdf(report, export_config, export_id)
            elif format_type == 'excel':
                export_result = self._export_to_excel(report, export_config, export_id)
            elif format_type == 'csv':
                export_result = self._export_to_csv(report, export_config, export_id)
            elif format_type == 'powerpoint':
                export_result = self._export_to_powerpoint(report, export_config, export_id)
            elif format_type == 'word':
                export_result = self._export_to_word(report, export_config, export_id)
            else:
                return {
                    'success': False,
                    'message': f'Format d\'export non supporté: {format_type}'
                }
            
            if export_result['success']:
                # Enregistrer l'export
                self._log_report_export(user, report, export_config, export_result)
                
                return {
                    'success': True,
                    'export_id': export_id,
                    'download_url': export_result['download_url'],
                    'file_name': export_result['file_name'],
                    'file_size': export_result['file_size'],
                    'expires_at': (datetime.now() + timedelta(days=7)).isoformat()
                }
            else:
                return export_result
                
        except Exception as e:
            _logger.error(f"Erreur export rapport: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur lors de l\'export: {str(e)}'
            }

    def _export_to_pdf(self, report, config, export_id):
        """Exporte un rapport en PDF"""
        try:
            # En production, utiliser une bibliothèque PDF comme ReportLab ou WeasyPrint
            file_name = f"rapport_{report['id']}_{export_id}.pdf"
            download_url = f"/downloads/exports/{file_name}"
            
            # Simuler la génération PDF
            pdf_options = {
                'quality': config.get('quality', 'high'),
                'include_charts': config.get('include_charts', True),
                'watermark': config.get('watermark', False),
                'password_protect': config.get('password_protect', False)
            }
            
            return {
                'success': True,
                'download_url': download_url,
                'file_name': file_name,
                'file_size': '2.8 MB',
                'generation_time': 15  # secondes
            }
        except Exception as e:
            _logger.error(f"Erreur export PDF: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur génération PDF: {str(e)}'
            }

    def _export_to_excel(self, report, config, export_id):
        """Exporte un rapport en Excel"""
        try:
            # En production, utiliser openpyxl ou xlsxwriter
            file_name = f"rapport_{report['id']}_{export_id}.xlsx"
            download_url = f"/downloads/exports/{file_name}"
            
            excel_options = {
                'include_data': config.get('include_data', True),
                'include_charts': config.get('include_charts', True),
                'multiple_sheets': config.get('options', {}).get('multiple_sheets', True)
            }
            
            return {
                'success': True,
                'download_url': download_url,
                'file_name': file_name,
                'file_size': '1.5 MB',
                'generation_time': 8
            }
        except Exception as e:
            _logger.error(f"Erreur export Excel: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur génération Excel: {str(e)}'
            }

    def _export_to_csv(self, report, config, export_id):
        """Exporte un rapport en CSV"""
        try:
            file_name = f"rapport_{report['id']}_{export_id}.csv"
            download_url = f"/downloads/exports/{file_name}"
            
            csv_options = {
                'delimiter': config.get('options', {}).get('delimiter', ','),
                'encoding': config.get('options', {}).get('encoding', 'utf-8'),
                'include_headers': config.get('options', {}).get('include_headers', True)
            }
            
            return {
                'success': True,
                'download_url': download_url,
                'file_name': file_name,
                'file_size': '0.8 MB',
                'generation_time': 3
            }
        except Exception as e:
            _logger.error(f"Erreur export CSV: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur génération CSV: {str(e)}'
            }

    def _export_to_powerpoint(self, report, config, export_id):
        """Exporte un rapport en PowerPoint"""
        try:
            # En production, utiliser python-pptx
            file_name = f"rapport_{report['id']}_{export_id}.pptx"
            download_url = f"/downloads/exports/{file_name}"
            
            ppt_options = {
                'template': config.get('options', {}).get('template', 'default'),
                'include_charts': config.get('include_charts', True),
                'slides_per_section': config.get('options', {}).get('slides_per_section', 3)
            }
            
            return {
                'success': True,
                'download_url': download_url,
                'file_name': file_name,
                'file_size': '4.2 MB',
                'generation_time': 20
            }
        except Exception as e:
            _logger.error(f"Erreur export PowerPoint: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur génération PowerPoint: {str(e)}'
            }

    def _export_to_word(self, report, config, export_id):
        """Exporte un rapport en Word"""
        try:
            # En production, utiliser python-docx
            file_name = f"rapport_{report['id']}_{export_id}.docx"
            download_url = f"/downloads/exports/{file_name}"
            
            word_options = {
                'template': config.get('options', {}).get('template', 'default'),
                'include_charts': config.get('include_charts', True),
                'table_of_contents': config.get('options', {}).get('table_of_contents', True)
            }
            
            return {
                'success': True,
                'download_url': download_url,
                'file_name': file_name,
                'file_size': '3.1 MB',
                'generation_time': 12
            }
        except Exception as e:
            _logger.error(f"Erreur export Word: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur génération Word: {str(e)}'
            }

    # ========== MÉTHODES DE PARTAGE ==========

    def _share_report(self, user, sharing_config):
        """Partage un rapport selon la configuration"""
        try:
            sharing_id = f"share_{datetime.now().timestamp()}"
            report_id = sharing_config['report_id']
            
            # Récupérer le rapport
            report = self._get_report_by_id(report_id)
            if not report:
                return {
                    'success': False,
                    'message': 'Rapport non trouvé'
                }
            
            # Vérifier les permissions
            if not self._can_share_report(user, report):
                return {
                    'success': False,
                    'message': 'Permissions insuffisantes pour partager ce rapport'
                }
            
            # Créer les liens de partage
            access_links = {}
            shared_with = []
            
            for recipient in sharing_config['recipients']:
                # Générer un token unique pour chaque destinataire
                share_token = self._generate_share_token(sharing_id, recipient, sharing_config)
                access_link = f"/shared/report/{share_token}"
                
                access_links[recipient] = {
                    'token': share_token,
                    'url': access_link,
                    'expires_at': sharing_config.get('expiry_date')
                }
                
                shared_with.append({
                    'recipient': recipient,
                    'access_level': sharing_config['access_level'],
                    'shared_at': datetime.now().isoformat()
                })
            
            # Enregistrer le partage
            sharing_record = self._create_sharing_record(sharing_id, user, sharing_config, access_links)
            
            # Envoyer les notifications si demandé
            notifications_sent = []
            if sharing_config.get('notify_recipients', True):
                notifications_sent = self._send_sharing_notifications(
                    user, report, sharing_config, access_links
                )
            
            return {
                'success': True,
                'sharing_id': sharing_id,
                'shared_with': shared_with,
                'access_links': access_links,
                'notifications_sent': notifications_sent
            }
            
        except Exception as e:
            _logger.error(f"Erreur partage rapport: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur lors du partage: {str(e)}'
            }

    def _generate_share_token(self, sharing_id, recipient, config):
        """Génère un token de partage unique"""
        try:
            import hashlib
            import secrets
            
            # Créer un token unique basé sur plusieurs éléments
            token_data = f"{sharing_id}_{recipient}_{datetime.now().timestamp()}_{secrets.token_hex(16)}"
            token = hashlib.sha256(token_data.encode()).hexdigest()[:32]
            
            return token
        except Exception as e:
            _logger.error(f"Erreur génération token: {str(e)}")
            return f"token_{datetime.now().timestamp()}"

    def _create_sharing_record(self, sharing_id, user, config, access_links):
        """Crée un enregistrement de partage"""
        try:
            sharing_record = {
                'id': sharing_id,
                'report_id': config['report_id'],
                'shared_by': user['id'],
                'shared_at': datetime.now().isoformat(),
                'sharing_type': config['sharing_type'],
                'access_level': config['access_level'],
                'expiry_date': config.get('expiry_date'),
                'message': config.get('message', ''),
                'allow_resharing': config.get('allow_resharing', False),
                'require_login': config.get('require_login', True),
                'recipients': config['recipients'],
                'access_links': access_links,
                'status': 'active'
            }
            
            # En production, sauvegarder en base de données
            # request.env['mairie.report.sharing'].create(sharing_record)
            
            return sharing_record
        except Exception as e:
            _logger.error(f"Erreur création enregistrement partage: {str(e)}")
            return {}

    def _send_sharing_notifications(self, user, report, config, access_links):
        """Envoie les notifications de partage"""
        try:
            notifications_sent = []
            
            for recipient in config['recipients']:
                if recipient in access_links:
                    # Préparer la notification
                    notification_data = {
                        'recipient': recipient,
                        'subject': f"Rapport partagé: {report.get('title', 'Rapport')}",
                        'message': self._format_sharing_message(user, report, config, access_links[recipient]),
                        'access_link': access_links[recipient]['url']
                    }
                    
                    # Envoyer la notification
                    # En production, utiliser le système de notifications
                    notification_result = self._send_sharing_notification(notification_data)
                    
                    if notification_result['success']:
                        notifications_sent.append({
                            'recipient': recipient,
                            'sent_at': datetime.now().isoformat(),
                            'method': 'email'
                        })
            
            return notifications_sent
        except Exception as e:
            _logger.error(f"Erreur envoi notifications partage: {str(e)}")
            return []

    def _format_sharing_message(self, user, report, config, access_info):
        """Formate le message de partage"""
        try:
            message = f"""
            Bonjour,
            
            {user['name']} a partagé avec vous le rapport "{report.get('title', 'Rapport')}" sur SAMA MAIRIE.
            
            {config.get('message', '')}
            
            Vous pouvez accéder au rapport en cliquant sur le lien suivant :
            {access_info['url']}
            
            Type d'accès : {config['sharing_type']}
            Niveau d'accès : {config['access_level']}
            
            {f"Ce lien expire le {access_info.get('expires_at', '')}" if access_info.get('expires_at') else ""}
            
            Cordialement,
            L'équipe SAMA MAIRIE
            """
            
            return message.strip()
        except Exception as e:
            _logger.error(f"Erreur formatage message: {str(e)}")
            return "Rapport partagé via SAMA MAIRIE"

    def _send_sharing_notification(self, notification_data):
        """Envoie une notification de partage"""
        try:
            # En production, utiliser le système d'email
            # mail_template = request.env['mail.template']
            # mail_template.send_mail(...)
            
            _logger.info(f"Notification partage envoyée: {notification_data}")
            
            return {
                'success': True,
                'sent_at': datetime.now().isoformat()
            }
        except Exception as e:
            _logger.error(f"Erreur envoi notification: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    # ========== MÉTHODES DE COLLABORATION ==========

    def _add_report_comment(self, user, comment_data):
        """Ajoute un commentaire sur un rapport"""
        try:
            comment_id = f"comment_{datetime.now().timestamp()}"
            
            # Créer le commentaire
            comment_record = {
                'id': comment_id,
                'report_id': comment_data['report_id'],
                'user_id': user['id'],
                'user_name': user['name'],
                'comment_text': comment_data['comment_text'],
                'section': comment_data.get('section', ''),
                'parent_comment_id': comment_data.get('parent_comment_id'),
                'is_private': comment_data.get('is_private', False),
                'mentions': comment_data.get('mentions', []),
                'created_at': datetime.now().isoformat(),
                'status': 'active'
            }
            
            # En production, sauvegarder en base de données
            # request.env['mairie.report.comment'].create(comment_record)
            
            # Envoyer les notifications aux utilisateurs mentionnés
            notifications_sent = []
            if comment_data.get('mentions'):
                notifications_sent = self._send_mention_notifications(comment_record)
            
            return {
                'success': True,
                'comment_id': comment_id,
                'created_at': comment_record['created_at'],
                'notifications_sent': notifications_sent
            }
            
        except Exception as e:
            _logger.error(f"Erreur ajout commentaire: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }

    def _send_mention_notifications(self, comment_record):
        """Envoie les notifications de mention"""
        try:
            notifications_sent = []
            
            for mentioned_user in comment_record['mentions']:
                notification_data = {
                    'recipient': mentioned_user,
                    'subject': f"Vous avez été mentionné dans un commentaire",
                    'message': f"{comment_record['user_name']} vous a mentionné dans un commentaire sur le rapport.",
                    'comment_text': comment_record['comment_text']
                }
                
                # Envoyer la notification
                result = self._send_sharing_notification(notification_data)
                if result['success']:
                    notifications_sent.append(mentioned_user)
            
            return notifications_sent
        except Exception as e:
            _logger.error(f"Erreur notifications mention: {str(e)}")
            return []

    # ========== MÉTHODES UTILITAIRES ==========

    def _is_report_user(self):
        """Vérifie si l'utilisateur peut utiliser les rapports"""
        try:
            user = request.env.user
            report_groups = [
                'mairie_services_citoyens.group_report_user',
                'mairie_services_citoyens.group_responsable_service',
                'mairie_services_citoyens.group_directeur'
            ]
            
            for group_xml_id in report_groups:
                try:
                    group = request.env.ref(group_xml_id)
                    if group in user.groups_id:
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            _logger.error(f"Erreur vérification utilisateur rapport: {str(e)}")
            return False

    def _get_current_user(self):
        """Récupère l'utilisateur actuel"""
        try:
            user = request.env.user
            return {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': 'report_user'
            }
        except Exception as e:
            _logger.error(f"Erreur récupération utilisateur: {str(e)}")
            return None

    def _get_shared_reports(self, user):
        """Récupère les rapports partagés par l'utilisateur"""
        try:
            # En production, récupérer depuis la base de données
            shared_reports = [
                {
                    'id': 'share_1',
                    'report_title': 'Rapport Performance Mensuel',
                    'shared_with': ['manager@mairie.sn', 'director@mairie.sn'],
                    'shared_at': (datetime.now() - timedelta(days=2)).isoformat(),
                    'access_level': 'read',
                    'status': 'active'
                }
            ]
            
            return shared_reports
        except Exception as e:
            _logger.error(f"Erreur récupération rapports partagés: {str(e)}")
            return []

    def _get_received_reports(self, user):
        """Récupère les rapports partagés avec l'utilisateur"""
        try:
            received_reports = [
                {
                    'id': 'received_1',
                    'report_title': 'Analyse Stratégique Q4',
                    'shared_by': 'Directeur Général',
                    'shared_at': (datetime.now() - timedelta(days=1)).isoformat(),
                    'access_level': 'read',
                    'status': 'unread'
                }
            ]
            
            return received_reports
        except Exception as e:
            _logger.error(f"Erreur récupération rapports reçus: {str(e)}")
            return []

    def _get_sharing_groups(self, user):
        """Récupère les groupes de partage"""
        try:
            groups = [
                {
                    'id': 'group_1',
                    'name': 'Direction',
                    'members': ['director@mairie.sn', 'manager@mairie.sn'],
                    'description': 'Équipe de direction'
                },
                {
                    'id': 'group_2',
                    'name': 'Responsables Services',
                    'members': ['resp1@mairie.sn', 'resp2@mairie.sn', 'resp3@mairie.sn'],
                    'description': 'Responsables de services'
                }
            ]
            
            return groups
        except Exception as e:
            _logger.error(f"Erreur récupération groupes: {str(e)}")
            return []

    def _get_sharing_statistics(self, user):
        """Récupère les statistiques de partage"""
        try:
            return {
                'reports_shared': 15,
                'reports_received': 8,
                'total_views': 245,
                'total_downloads': 67,
                'active_shares': 12
            }
        except Exception as e:
            _logger.error(f"Erreur statistiques partage: {str(e)}")
            return {}

    def _get_report_by_id(self, report_id):
        """Récupère un rapport par son ID"""
        try:
            # En production, récupérer depuis la base de données
            # Pour l'instant, simuler
            return {
                'id': report_id,
                'title': 'Rapport Performance Services',
                'type': 'performance',
                'created_at': datetime.now().isoformat(),
                'created_by': 'Gestionnaire',
                'status': 'completed'
            }
        except Exception as e:
            _logger.error(f"Erreur récupération rapport: {str(e)}")
            return None

    def _can_export_report(self, user, report):
        """Vérifie si un utilisateur peut exporter un rapport"""
        try:
            # Vérifier les permissions selon le rôle et le rapport
            return True  # Simulation
        except Exception as e:
            _logger.error(f"Erreur vérification export: {str(e)}")
            return False

    def _can_share_report(self, user, report):
        """Vérifie si un utilisateur peut partager un rapport"""
        try:
            # Vérifier les permissions selon le rôle et le rapport
            return True  # Simulation
        except Exception as e:
            _logger.error(f"Erreur vérification partage: {str(e)}")
            return False

    def _get_export_formats(self, report):
        """Récupère les formats d'export disponibles pour un rapport"""
        try:
            return [
                {
                    'id': 'pdf',
                    'name': 'PDF',
                    'description': 'Format PDF pour impression et archivage',
                    'icon': 'fa-file-pdf',
                    'supports_charts': True
                },
                {
                    'id': 'excel',
                    'name': 'Excel',
                    'description': 'Fichier Excel pour analyse de données',
                    'icon': 'fa-file-excel',
                    'supports_charts': True
                },
                {
                    'id': 'csv',
                    'name': 'CSV',
                    'description': 'Données brutes en format CSV',
                    'icon': 'fa-file-csv',
                    'supports_charts': False
                },
                {
                    'id': 'powerpoint',
                    'name': 'PowerPoint',
                    'description': 'Présentation PowerPoint',
                    'icon': 'fa-file-powerpoint',
                    'supports_charts': True
                },
                {
                    'id': 'word',
                    'name': 'Word',
                    'description': 'Document Word',
                    'icon': 'fa-file-word',
                    'supports_charts': True
                }
            ]
        except Exception as e:
            _logger.error(f"Erreur formats export: {str(e)}")
            return []

    def _get_export_options(self, report):
        """Récupère les options d'export pour un rapport"""
        try:
            return {
                'quality_options': ['low', 'medium', 'high'],
                'include_data': True,
                'include_charts': True,
                'password_protect': False,
                'watermark': False,
                'custom_templates': ['default', 'executive', 'detailed']
            }
        except Exception as e:
            _logger.error(f"Erreur options export: {str(e)}")
            return {}

    def _validate_export_config(self, config):
        """Valide la configuration d'export"""
        try:
            if not config.get('report_id'):
                return {'valid': False, 'message': 'ID de rapport requis'}
            
            if not config.get('format'):
                return {'valid': False, 'message': 'Format d\'export requis'}
            
            valid_formats = ['pdf', 'excel', 'csv', 'powerpoint', 'word']
            if config['format'] not in valid_formats:
                return {'valid': False, 'message': f'Format non supporté: {config["format"]}'}
            
            return {'valid': True, 'message': 'Configuration valide'}
        except Exception as e:
            return {'valid': False, 'message': f'Erreur de validation: {str(e)}'}

    def _validate_sharing_config(self, config):
        """Valide la configuration de partage"""
        try:
            if not config.get('report_id'):
                return {'valid': False, 'message': 'ID de rapport requis'}
            
            if not config.get('recipients'):
                return {'valid': False, 'message': 'Destinataires requis'}
            
            valid_sharing_types = ['view', 'download', 'edit']
            if config.get('sharing_type') not in valid_sharing_types:
                return {'valid': False, 'message': 'Type de partage invalide'}
            
            return {'valid': True, 'message': 'Configuration valide'}
        except Exception as e:
            return {'valid': False, 'message': f'Erreur de validation: {str(e)}'}

    def _create_sharing_schedule(self, user, config):
        """Crée une planification de partage"""
        try:
            schedule_id = f"schedule_{datetime.now().timestamp()}"
            
            # En production, créer en base de données
            # request.env['mairie.report.sharing.schedule'].create(config)
            
            # Calculer la prochaine exécution
            next_execution = self._calculate_next_sharing_execution(config)
            
            return {
                'success': True,
                'schedule_id': schedule_id,
                'next_execution': next_execution.isoformat()
            }
        except Exception as e:
            _logger.error(f"Erreur création planification: {str(e)}")
            return {
                'success': False,
                'message': f'Erreur: {str(e)}'
            }

    def _calculate_next_sharing_execution(self, config):
        """Calcule la prochaine exécution de partage"""
        try:
            schedule_type = config.get('schedule_type', 'weekly')
            
            if schedule_type == 'daily':
                return datetime.now() + timedelta(days=1)
            elif schedule_type == 'weekly':
                return datetime.now() + timedelta(weeks=1)
            elif schedule_type == 'monthly':
                return datetime.now() + timedelta(days=30)
            else:
                return datetime.now() + timedelta(days=7)
        except Exception as e:
            _logger.error(f"Erreur calcul prochaine exécution: {str(e)}")
            return datetime.now() + timedelta(days=1)

    def _validate_share_token(self, token):
        """Valide un token de partage"""
        try:
            # En production, vérifier en base de données
            # Pour l'instant, simuler
            
            if len(token) == 32:  # Token valide
                return {
                    'report_id': 1,
                    'sharing_type': 'view',
                    'access_level': 'read',
                    'expires_at': (datetime.now() + timedelta(days=7)).isoformat(),
                    'shared_by': 'Gestionnaire'
                }
            
            return None
        except Exception as e:
            _logger.error(f"Erreur validation token: {str(e)}")
            return None

    def _can_access_shared_report(self, sharing_info, user):
        """Vérifie si un utilisateur peut accéder à un rapport partagé"""
        try:
            # Vérifier l'expiration
            if sharing_info.get('expires_at'):
                expiry_date = datetime.fromisoformat(sharing_info['expires_at'])
                if datetime.now() > expiry_date:
                    return False
            
            # Vérifier les exigences de connexion
            if sharing_info.get('require_login', True) and user.id == request.env.ref('base.public_user').id:
                return False
            
            return True
        except Exception as e:
            _logger.error(f"Erreur vérification accès partagé: {str(e)}")
            return False

    def _log_shared_report_access(self, sharing_info, user):
        """Enregistre l'accès à un rapport partagé"""
        try:
            access_log = {
                'report_id': sharing_info['report_id'],
                'user_id': user.id,
                'access_time': datetime.now().isoformat(),
                'ip_address': request.httprequest.remote_addr,
                'user_agent': request.httprequest.user_agent.string
            }
            
            # En production, sauvegarder en base de données
            _logger.info(f"Accès rapport partagé: {access_log}")
        except Exception as e:
            _logger.error(f"Erreur log accès: {str(e)}")

    def _log_report_export(self, user, report, config, result):
        """Enregistre un export de rapport"""
        try:
            export_log = {
                'report_id': report['id'],
                'user_id': user['id'],
                'export_format': config['format'],
                'export_time': datetime.now().isoformat(),
                'file_size': result.get('file_size'),
                'success': result.get('success', False)
            }
            
            # En production, sauvegarder en base de données
            _logger.info(f"Export rapport: {export_log}")
        except Exception as e:
            _logger.error(f"Erreur log export: {str(e)}")

    def _get_report_versions(self, report_id):
        """Récupère les versions d'un rapport"""
        try:
            # En production, récupérer depuis la base de données
            versions = [
                {
                    'version': '1.0',
                    'created_at': (datetime.now() - timedelta(days=30)).isoformat(),
                    'created_by': 'Gestionnaire',
                    'changes': 'Version initiale',
                    'is_current': False
                },
                {
                    'version': '1.1',
                    'created_at': (datetime.now() - timedelta(days=15)).isoformat(),
                    'created_by': 'Gestionnaire',
                    'changes': 'Ajout métriques satisfaction',
                    'is_current': False
                },
                {
                    'version': '1.2',
                    'created_at': datetime.now().isoformat(),
                    'created_by': 'Gestionnaire',
                    'changes': 'Mise à jour données Q4',
                    'is_current': True
                }
            ]
            
            return versions
        except Exception as e:
            _logger.error(f"Erreur récupération versions: {str(e)}")
            return []

    def _get_current_version(self, report_id):
        """Récupère la version actuelle d'un rapport"""
        try:
            versions = self._get_report_versions(report_id)
            for version in versions:
                if version.get('is_current', False):
                    return version
            return versions[-1] if versions else None
        except Exception as e:
            _logger.error(f"Erreur version actuelle: {str(e)}")
            return None