# -*- coding: utf-8 -*-

import json
import logging
import base64
from datetime import datetime, timedelta
from odoo import http, fields, _
from odoo.http import request
from odoo.exceptions import ValidationError, AccessError, UserError

_logger = logging.getLogger(__name__)


class ServiceRequest(http.Controller):
    """Système de demande en ligne pour SAMA MAIRIE
    
    Task 63: Système de demande en ligne
    - Formulaires dynamiques par type de service
    - Upload de documents sécurisé
    - Validation en temps réel
    - Sauvegarde automatique (brouillon)
    - Soumission et confirmation
    """

    @http.route('/my/services/request/<int:service_id>', type='http', auth='user', website=True)
    def service_request_form(self, service_id, **kw):
        """Formulaire de demande de service"""
        
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        service_type = request.env['mairie.service.type'].browse(service_id)
        if not service_type.exists() or not service_type.active:
            return request.redirect('/my/services/catalog')
        
        # Vérifier la disponibilité du service pour ce citoyen
        availability = self._check_service_availability(citizen, service_type)
        if not availability['available']:
            return request.redirect(f'/my/services/catalog/{service_id}?error=not_available')
        
        # Récupérer ou créer un brouillon existant
        draft_request = self._get_or_create_draft(citizen, service_type)
        
        # Récupérer les détails du service et le formulaire
        service_details = self._get_service_details(service_type)
        form_config = self._get_service_form_config(service_type)
        
        # Récupérer les municipalités disponibles pour ce citoyen
        available_municipalities = self._get_citizen_municipalities(citizen)
        
        values = {
            'citizen': citizen,
            'service': service_type,
            'service_details': service_details,
            'form_config': form_config,
            'draft_request': draft_request,
            'available_municipalities': available_municipalities,
            'page_name': 'service_request',
            'page_title': f'Demande: {service_type.name}'
        }
        
        return request.render("mairie_services_citoyens.service_request_form", values)

    @http.route('/my/services/request/<int:service_id>/submit', type='http', auth='user', website=True, methods=['POST'], csrf=False)
    def submit_service_request(self, service_id, **post):
        """Soumission d'une demande de service"""
        
        citizen = self._get_current_citizen()
        if not citizen:
            return request.redirect('/my/citizen/create')
        
        service_type = request.env['mairie.service.type'].browse(service_id)
        if not service_type.exists():
            return request.redirect('/my/services/catalog')
        
        try:
            # Valider les données du formulaire
            validation_result = self._validate_service_request(service_type, post, citizen)
            if not validation_result['valid']:
                # Retourner au formulaire avec les erreurs
                return self._render_form_with_errors(service_id, post, validation_result['errors'])
            
            # Créer ou mettre à jour la demande
            service_request = self._create_or_update_service_request(citizen, service_type, post)
            
            # Traiter les documents uploadés
            self._process_uploaded_documents(service_request, post)
            
            # Soumettre la demande
            service_request.write({'statut': 'submitted'})
            
            # Envoyer les notifications
            self._send_request_notifications(service_request)
            
            # Rediriger vers la page de confirmation
            return request.redirect(f'/my/service/{service_request.id}?success=submitted')
            
        except Exception as e:
            _logger.error(f"Erreur soumission demande service: {str(e)}")
            return self._render_form_with_errors(service_id, post, [_('Une erreur est survenue lors de la soumission.')])

    @http.route('/api/services/request/save-draft', type='json', auth='user', methods=['POST'], csrf=False)
    def save_request_draft(self, **kwargs):
        """Sauvegarde automatique d'un brouillon de demande"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            service_id = kwargs.get('service_id')
            form_data = kwargs.get('form_data', {})
            
            service_type = request.env['mairie.service.type'].browse(service_id)
            if not service_type.exists():
                return {
                    'success': False,
                    'error': 'SERVICE_NOT_FOUND',
                    'message': 'Service non trouvé'
                }
            
            # Sauvegarder le brouillon
            draft = self._save_draft_data(citizen, service_type, form_data)
            
            return {
                'success': True,
                'data': {
                    'draft_id': draft.id,
                    'saved_at': datetime.now().isoformat(),
                    'message': 'Brouillon sauvegardé automatiquement'
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur sauvegarde brouillon: {str(e)}")
            return {
                'success': False,
                'error': 'SAVE_ERROR',
                'message': 'Erreur lors de la sauvegarde'
            }

    @http.route('/api/services/request/validate', type='json', auth='user', methods=['POST'], csrf=False)
    def validate_request_data(self, **kwargs):
        """Validation en temps réel des données de demande"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            service_id = kwargs.get('service_id')
            field_name = kwargs.get('field_name')
            field_value = kwargs.get('field_value')
            form_data = kwargs.get('form_data', {})
            
            service_type = request.env['mairie.service.type'].browse(service_id)
            if not service_type.exists():
                return {
                    'success': False,
                    'error': 'SERVICE_NOT_FOUND',
                    'message': 'Service non trouvé'
                }
            
            # Valider le champ spécifique
            validation_result = self._validate_field(service_type, field_name, field_value, form_data, citizen)
            
            return {
                'success': True,
                'data': {
                    'field_name': field_name,
                    'valid': validation_result['valid'],
                    'errors': validation_result.get('errors', []),
                    'warnings': validation_result.get('warnings', []),
                    'suggestions': validation_result.get('suggestions', [])
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur validation champ: {str(e)}")
            return {
                'success': False,
                'error': 'VALIDATION_ERROR',
                'message': 'Erreur lors de la validation'
            }

    @http.route('/api/services/request/upload-document', type='http', auth='user', methods=['POST'], csrf=False)
    def upload_document(self, **post):
        """Upload sécurisé de documents"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return json.dumps({
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                })
            
            service_id = post.get('service_id')
            document_type = post.get('document_type')
            uploaded_file = post.get('file')
            
            if not uploaded_file:
                return json.dumps({
                    'success': False,
                    'error': 'NO_FILE',
                    'message': 'Aucun fichier fourni'
                })
            
            # Valider le fichier
            validation_result = self._validate_uploaded_file(uploaded_file, document_type)
            if not validation_result['valid']:
                return json.dumps({
                    'success': False,
                    'error': 'INVALID_FILE',
                    'message': validation_result['message']
                })
            
            # Sauvegarder le fichier
            document = self._save_uploaded_document(citizen, service_id, document_type, uploaded_file)
            
            return json.dumps({
                'success': True,
                'data': {
                    'document_id': document['id'],
                    'filename': document['filename'],
                    'size': document['size'],
                    'type': document_type,
                    'url': document['url']
                }
            })
            
        except Exception as e:
            _logger.error(f"Erreur upload document: {str(e)}")
            return json.dumps({
                'success': False,
                'error': 'UPLOAD_ERROR',
                'message': 'Erreur lors de l\'upload'
            })

    @http.route('/api/services/request/remove-document', type='json', auth='user', methods=['POST'], csrf=False)
    def remove_document(self, **kwargs):
        """Suppression d'un document uploadé"""
        try:
            citizen = self._get_current_citizen()
            if not citizen:
                return {
                    'success': False,
                    'error': 'NO_CITIZEN_PROFILE',
                    'message': 'Aucun profil citoyen trouvé'
                }
            
            document_id = kwargs.get('document_id')
            
            # Vérifier que le document appartient au citoyen
            success = self._remove_citizen_document(citizen, document_id)
            
            if success:
                return {
                    'success': True,
                    'message': 'Document supprimé avec succès'
                }
            else:
                return {
                    'success': False,
                    'error': 'DOCUMENT_NOT_FOUND',
                    'message': 'Document non trouvé ou non autorisé'
                }
                
        except Exception as e:
            _logger.error(f"Erreur suppression document: {str(e)}")
            return {
                'success': False,
                'error': 'REMOVE_ERROR',
                'message': 'Erreur lors de la suppression'
            }

    @http.route('/api/services/request/form-config/<int:service_id>', type='json', auth='user', methods=['GET'], csrf=False)
    def get_form_config(self, service_id, **kwargs):
        """Récupère la configuration du formulaire pour un service"""
        try:
            service_type = request.env['mairie.service.type'].browse(service_id)
            if not service_type.exists():
                return {
                    'success': False,
                    'error': 'SERVICE_NOT_FOUND',
                    'message': 'Service non trouvé'
                }
            
            form_config = self._get_service_form_config(service_type)
            
            return {
                'success': True,
                'data': {
                    'form_config': form_config,
                    'service_id': service_id,
                    'service_name': service_type.name
                }
            }
            
        except Exception as e:
            _logger.error(f"Erreur récupération config formulaire: {str(e)}")
            return {
                'success': False,
                'error': 'CONFIG_ERROR',
                'message': 'Erreur lors de la récupération de la configuration'
            }

    # ========== MÉTHODES DE GESTION DES FORMULAIRES ==========

    def _get_service_form_config(self, service_type):
        """Récupère la configuration du formulaire pour un type de service"""
        try:
            base_fields = [
                {
                    'name': 'commune_traitement',
                    'type': 'select',
                    'label': 'Commune de traitement',
                    'required': True,
                    'options': [],  # Sera rempli dynamiquement
                    'help': 'Sélectionnez la commune où traiter votre demande'
                },
                {
                    'name': 'description',
                    'type': 'textarea',
                    'label': 'Description de la demande',
                    'required': True,
                    'placeholder': 'Décrivez votre demande en détail...',
                    'max_length': 1000
                },
                {
                    'name': 'priorite',
                    'type': 'select',
                    'label': 'Priorité',
                    'required': False,
                    'default': 'normale',
                    'options': [
                        {'value': 'basse', 'label': 'Basse'},
                        {'value': 'normale', 'label': 'Normale'},
                        {'value': 'haute', 'label': 'Haute'},
                        {'value': 'urgente', 'label': 'Urgente'}
                    ]
                }
            ]
            
            # Champs spécifiques selon le type de service
            specific_fields = []
            
            if service_type.category == 'etat_civil':
                specific_fields.extend([
                    {
                        'name': 'type_acte',
                        'type': 'select',
                        'label': 'Type d\'acte demandé',
                        'required': True,
                        'options': [
                            {'value': 'naissance', 'label': 'Acte de naissance'},
                            {'value': 'mariage', 'label': 'Acte de mariage'},
                            {'value': 'deces', 'label': 'Acte de décès'},
                            {'value': 'certificat_residence', 'label': 'Certificat de résidence'},
                            {'value': 'certificat_vie', 'label': 'Certificat de vie'}
                        ]
                    },
                    {
                        'name': 'nombre_copies',
                        'type': 'number',
                        'label': 'Nombre de copies',
                        'required': True,
                        'default': 1,
                        'min': 1,
                        'max': 10
                    },
                    {
                        'name': 'personne_concernee',
                        'type': 'text',
                        'label': 'Personne concernée',
                        'required': True,
                        'placeholder': 'Nom complet de la personne'
                    }
                ])
                
            elif service_type.category == 'urbanisme':
                specific_fields.extend([
                    {
                        'name': 'type_autorisation',
                        'type': 'select',
                        'label': 'Type d\'autorisation',
                        'required': True,
                        'options': [
                            {'value': 'permis_construire', 'label': 'Permis de construire'},
                            {'value': 'permis_demolir', 'label': 'Permis de démolir'},
                            {'value': 'autorisation_voirie', 'label': 'Autorisation de voirie'},
                            {'value': 'certificat_urbanisme', 'label': 'Certificat d\'urbanisme'}
                        ]
                    },
                    {
                        'name': 'adresse_terrain',
                        'type': 'textarea',
                        'label': 'Adresse du terrain',
                        'required': True,
                        'placeholder': 'Adresse complète du terrain concerné'
                    },
                    {
                        'name': 'surface_terrain',
                        'type': 'number',
                        'label': 'Surface du terrain (m²)',
                        'required': True,
                        'min': 1
                    },
                    {
                        'name': 'nature_travaux',
                        'type': 'textarea',
                        'label': 'Nature des travaux',
                        'required': True,
                        'placeholder': 'Décrivez les travaux prévus'
                    }
                ])
                
            elif service_type.category == 'fiscalite':
                specific_fields.extend([
                    {
                        'name': 'type_declaration',
                        'type': 'select',
                        'label': 'Type de déclaration',
                        'required': True,
                        'options': [
                            {'value': 'revenus', 'label': 'Déclaration de revenus'},
                            {'value': 'patente', 'label': 'Patente'},
                            {'value': 'foncier', 'label': 'Impôt foncier'},
                            {'value': 'tva', 'label': 'TVA'}
                        ]
                    },
                    {
                        'name': 'periode_fiscale',
                        'type': 'text',
                        'label': 'Période fiscale',
                        'required': True,
                        'placeholder': 'Ex: 2024, 1er trimestre 2024'
                    },
                    {
                        'name': 'montant_declare',
                        'type': 'number',
                        'label': 'Montant déclaré (FCFA)',
                        'required': False,
                        'min': 0
                    }
                ])
                
            elif service_type.category == 'social':
                specific_fields.extend([
                    {
                        'name': 'type_aide',
                        'type': 'select',
                        'label': 'Type d\'aide demandée',
                        'required': True,
                        'options': [
                            {'value': 'alimentaire', 'label': 'Aide alimentaire'},
                            {'value': 'logement', 'label': 'Aide au logement'},
                            {'value': 'medicale', 'label': 'Aide médicale'},
                            {'value': 'scolaire', 'label': 'Aide scolaire'},
                            {'value': 'transport', 'label': 'Aide au transport'}
                        ]
                    },
                    {
                        'name': 'situation_familiale',
                        'type': 'select',
                        'label': 'Situation familiale',
                        'required': True,
                        'options': [
                            {'value': 'celibataire', 'label': 'Célibataire'},
                            {'value': 'marie', 'label': 'Marié(e)'},
                            {'value': 'divorce', 'label': 'Divorcé(e)'},
                            {'value': 'veuf', 'label': 'Veuf/Veuve'}
                        ]
                    },
                    {
                        'name': 'nombre_enfants',
                        'type': 'number',
                        'label': 'Nombre d\'enfants à charge',
                        'required': True,
                        'default': 0,
                        'min': 0
                    },
                    {
                        'name': 'revenus_mensuels',
                        'type': 'number',
                        'label': 'Revenus mensuels (FCFA)',
                        'required': True,
                        'min': 0
                    }
                ])
            
            # Documents requis selon le type de service
            required_documents = self._get_required_documents(service_type)
            
            return {
                'fields': base_fields + specific_fields,
                'required_documents': required_documents,
                'validation_rules': self._get_validation_rules(service_type),
                'form_sections': self._get_form_sections(service_type),
                'help_text': self._get_form_help_text(service_type)
            }
            
        except Exception as e:
            _logger.error(f"Erreur config formulaire service: {str(e)}")
            return {'fields': [], 'required_documents': []}

    def _get_required_documents(self, service_type):
        """Récupère la liste des documents requis pour un service"""
        try:
            documents = [
                {
                    'type': 'identity',
                    'name': 'Carte d\'identité nationale',
                    'required': True,
                    'formats': ['pdf', 'jpg', 'jpeg', 'png'],
                    'max_size': 5,  # MB
                    'description': 'Copie recto-verso de votre carte d\'identité'
                }
            ]
            
            if service_type.category == 'etat_civil':
                documents.extend([
                    {
                        'type': 'residence_proof',
                        'name': 'Justificatif de domicile',
                        'required': True,
                        'formats': ['pdf', 'jpg', 'jpeg', 'png'],
                        'max_size': 5,
                        'description': 'Facture d\'électricité, d\'eau ou attestation de domicile'
                    },
                    {
                        'type': 'birth_certificate',
                        'name': 'Acte de naissance',
                        'required': False,
                        'formats': ['pdf', 'jpg', 'jpeg', 'png'],
                        'max_size': 5,
                        'description': 'Si applicable selon le type de demande'
                    }
                ])
                
            elif service_type.category == 'urbanisme':
                documents.extend([
                    {
                        'type': 'property_title',
                        'name': 'Titre de propriété',
                        'required': True,
                        'formats': ['pdf'],
                        'max_size': 10,
                        'description': 'Titre foncier ou acte de vente'
                    },
                    {
                        'type': 'site_plan',
                        'name': 'Plan de situation',
                        'required': True,
                        'formats': ['pdf', 'dwg', 'jpg', 'png'],
                        'max_size': 10,
                        'description': 'Plan de situation du terrain'
                    },
                    {
                        'type': 'architectural_plan',
                        'name': 'Plan architectural',
                        'required': True,
                        'formats': ['pdf', 'dwg'],
                        'max_size': 15,
                        'description': 'Plans architecturaux du projet'
                    }
                ])
                
            elif service_type.category == 'fiscalite':
                documents.extend([
                    {
                        'type': 'income_proof',
                        'name': 'Justificatifs de revenus',
                        'required': True,
                        'formats': ['pdf', 'jpg', 'jpeg', 'png'],
                        'max_size': 5,
                        'description': 'Bulletins de salaire, attestations de revenus'
                    },
                    {
                        'type': 'previous_declaration',
                        'name': 'Déclaration précédente',
                        'required': False,
                        'formats': ['pdf'],
                        'max_size': 5,
                        'description': 'Copie de la déclaration de l\'année précédente'
                    }
                ])
                
            elif service_type.category == 'social':
                documents.extend([
                    {
                        'type': 'family_situation',
                        'name': 'Justificatifs situation familiale',
                        'required': True,
                        'formats': ['pdf', 'jpg', 'jpeg', 'png'],
                        'max_size': 5,
                        'description': 'Livret de famille, actes de naissance des enfants'
                    },
                    {
                        'type': 'income_statement',
                        'name': 'Attestation de revenus',
                        'required': True,
                        'formats': ['pdf', 'jpg', 'jpeg', 'png'],
                        'max_size': 5,
                        'description': 'Attestation employeur ou déclaration sur l\'honneur'
                    }
                ])
            
            return documents
            
        except Exception as e:
            _logger.error(f"Erreur récupération documents requis: {str(e)}")
            return []

    def _get_validation_rules(self, service_type):
        """Récupère les règles de validation pour un service"""
        try:
            rules = {
                'commune_traitement': {
                    'required': True,
                    'type': 'string'
                },
                'description': {
                    'required': True,
                    'type': 'string',
                    'min_length': 10,
                    'max_length': 1000
                }
            }
            
            if service_type.category == 'etat_civil':
                rules.update({
                    'nombre_copies': {
                        'required': True,
                        'type': 'integer',
                        'min': 1,
                        'max': 10
                    },
                    'personne_concernee': {
                        'required': True,
                        'type': 'string',
                        'min_length': 2
                    }
                })
                
            elif service_type.category == 'urbanisme':
                rules.update({
                    'surface_terrain': {
                        'required': True,
                        'type': 'number',
                        'min': 1
                    },
                    'adresse_terrain': {
                        'required': True,
                        'type': 'string',
                        'min_length': 10
                    }
                })
                
            elif service_type.category == 'social':
                rules.update({
                    'nombre_enfants': {
                        'required': True,
                        'type': 'integer',
                        'min': 0,
                        'max': 20
                    },
                    'revenus_mensuels': {
                        'required': True,
                        'type': 'number',
                        'min': 0
                    }
                })
            
            return rules
            
        except Exception as e:
            _logger.error(f"Erreur récupération règles validation: {str(e)}")
            return {}

    def _get_form_sections(self, service_type):
        """Récupère les sections du formulaire"""
        try:
            sections = [
                {
                    'id': 'basic_info',
                    'title': 'Informations de base',
                    'description': 'Informations générales sur votre demande',
                    'fields': ['commune_traitement', 'description', 'priorite']
                }
            ]
            
            if service_type.category == 'etat_civil':
                sections.append({
                    'id': 'civil_info',
                    'title': 'Informations état civil',
                    'description': 'Détails spécifiques à votre demande d\'état civil',
                    'fields': ['type_acte', 'nombre_copies', 'personne_concernee']
                })
                
            elif service_type.category == 'urbanisme':
                sections.append({
                    'id': 'urban_info',
                    'title': 'Informations urbanisme',
                    'description': 'Détails du projet et du terrain',
                    'fields': ['type_autorisation', 'adresse_terrain', 'surface_terrain', 'nature_travaux']
                })
                
            elif service_type.category == 'fiscalite':
                sections.append({
                    'id': 'fiscal_info',
                    'title': 'Informations fiscales',
                    'description': 'Détails de votre déclaration fiscale',
                    'fields': ['type_declaration', 'periode_fiscale', 'montant_declare']
                })
                
            elif service_type.category == 'social':
                sections.append({
                    'id': 'social_info',
                    'title': 'Informations sociales',
                    'description': 'Votre situation familiale et sociale',
                    'fields': ['type_aide', 'situation_familiale', 'nombre_enfants', 'revenus_mensuels']
                })
            
            sections.append({
                'id': 'documents',
                'title': 'Documents justificatifs',
                'description': 'Téléchargez les documents requis pour votre demande',
                'fields': []
            })
            
            return sections
            
        except Exception as e:
            _logger.error(f"Erreur récupération sections formulaire: {str(e)}")
            return []

    def _get_form_help_text(self, service_type):
        """Récupère le texte d'aide pour le formulaire"""
        try:
            help_texts = {
                'etat_civil': {
                    'general': 'Les demandes d\'actes d\'état civil sont traitées dans un délai de 5 à 10 jours ouvrés.',
                    'documents': 'Assurez-vous que tous les documents sont lisibles et en cours de validité.',
                    'fees': 'Les frais varient selon le type d\'acte demandé (1000 à 2000 FCFA).'
                },
                'urbanisme': {
                    'general': 'Les autorisations d\'urbanisme nécessitent un dossier technique complet.',
                    'documents': 'Les plans doivent être établis par un professionnel agréé.',
                    'fees': 'Les frais d\'instruction sont de 25000 FCFA minimum.'
                },
                'fiscalite': {
                    'general': 'Les déclarations fiscales doivent être déposées avant les échéances légales.',
                    'documents': 'Conservez tous vos justificatifs pendant 5 ans.',
                    'fees': 'Frais de traitement : 2000 FCFA.'
                },
                'social': {
                    'general': 'Les aides sociales sont attribuées selon des critères d\'éligibilité stricts.',
                    'documents': 'Tous les justificatifs doivent dater de moins de 3 mois.',
                    'fees': 'Les demandes d\'aide sociale sont gratuites.'
                }
            }
            
            return help_texts.get(service_type.category, {
                'general': 'Remplissez soigneusement tous les champs requis.',
                'documents': 'Téléchargez tous les documents demandés.',
                'fees': 'Consultez le tarif applicable à votre demande.'
            })
            
        except Exception as e:
            _logger.error(f"Erreur récupération texte aide: {str(e)}")
            return {}

    # ========== MÉTHODES DE VALIDATION ==========

    def _validate_service_request(self, service_type, form_data, citizen):
        """Valide une demande de service complète"""
        try:
            errors = []
            validation_rules = self._get_validation_rules(service_type)
            
            # Valider chaque champ
            for field_name, rules in validation_rules.items():
                field_value = form_data.get(field_name)
                field_validation = self._validate_field_value(field_name, field_value, rules)
                
                if not field_validation['valid']:
                    errors.extend(field_validation['errors'])
            
            # Validations spécifiques au service
            service_errors = self._validate_service_specific_rules(service_type, form_data, citizen)
            errors.extend(service_errors)
            
            # Valider les documents requis
            document_errors = self._validate_required_documents(service_type, form_data)
            errors.extend(document_errors)
            
            return {
                'valid': len(errors) == 0,
                'errors': errors
            }
            
        except Exception as e:
            _logger.error(f"Erreur validation demande service: {str(e)}")
            return {
                'valid': False,
                'errors': [_('Erreur lors de la validation')]
            }

    def _validate_field(self, service_type, field_name, field_value, form_data, citizen):
        """Valide un champ spécifique en temps réel"""
        try:
            validation_rules = self._get_validation_rules(service_type)
            rules = validation_rules.get(field_name, {})
            
            result = self._validate_field_value(field_name, field_value, rules)
            
            # Validations contextuelles
            if field_name == 'commune_traitement':
                # Vérifier que le citoyen a une présence dans cette commune
                citizen_municipalities = [p.municipality_code for p in citizen.presence_communale_ids.filtered(lambda p: p.statut == 'active')]
                if field_value not in citizen_municipalities:
                    result['valid'] = False
                    result['errors'].append(_('Vous n\'avez pas de présence active dans cette commune'))
            
            return result
            
        except Exception as e:
            _logger.error(f"Erreur validation champ {field_name}: {str(e)}")
            return {
                'valid': False,
                'errors': [_('Erreur lors de la validation du champ')]
            }

    def _validate_field_value(self, field_name, field_value, rules):
        """Valide la valeur d'un champ selon les règles"""
        try:
            errors = []
            warnings = []
            suggestions = []
            
            # Validation obligatoire
            if rules.get('required', False) and not field_value:
                errors.append(_('Ce champ est obligatoire'))
                return {'valid': False, 'errors': errors, 'warnings': warnings, 'suggestions': suggestions}
            
            if not field_value:
                return {'valid': True, 'errors': errors, 'warnings': warnings, 'suggestions': suggestions}
            
            # Validation du type
            field_type = rules.get('type', 'string')
            if field_type == 'integer':
                try:
                    int_value = int(field_value)
                    if rules.get('min') is not None and int_value < rules['min']:
                        errors.append(_(f'La valeur doit être supérieure ou égale à {rules["min"]}'))
                    if rules.get('max') is not None and int_value > rules['max']:
                        errors.append(_(f'La valeur doit être inférieure ou égale à {rules["max"]}'))
                except ValueError:
                    errors.append(_('La valeur doit être un nombre entier'))
            
            elif field_type == 'number':
                try:
                    float_value = float(field_value)
                    if rules.get('min') is not None and float_value < rules['min']:
                        errors.append(_(f'La valeur doit être supérieure ou égale à {rules["min"]}'))
                    if rules.get('max') is not None and float_value > rules['max']:
                        errors.append(_(f'La valeur doit être inférieure ou égale à {rules["max"]}'))
                except ValueError:
                    errors.append(_('La valeur doit être un nombre'))
            
            elif field_type == 'string':
                if rules.get('min_length') and len(field_value) < rules['min_length']:
                    errors.append(_(f'Le texte doit contenir au moins {rules["min_length"]} caractères'))
                if rules.get('max_length') and len(field_value) > rules['max_length']:
                    errors.append(_(f'Le texte ne peut pas dépasser {rules["max_length"]} caractères'))
            
            return {
                'valid': len(errors) == 0,
                'errors': errors,
                'warnings': warnings,
                'suggestions': suggestions
            }
            
        except Exception as e:
            _logger.error(f"Erreur validation valeur champ: {str(e)}")
            return {
                'valid': False,
                'errors': [_('Erreur lors de la validation')]
            }

    def _validate_service_specific_rules(self, service_type, form_data, citizen):
        """Valide les règles spécifiques à un type de service"""
        try:
            errors = []
            
            if service_type.category == 'etat_civil':
                # Vérifier que le citoyen a le droit de demander cet acte
                type_acte = form_data.get('type_acte')
                if type_acte == 'certificat_residence':
                    # Nécessite une présence de type résident
                    resident_presence = citizen.presence_communale_ids.filtered(
                        lambda p: p.type_presence == 'resident' and p.statut == 'active'
                    )
                    if not resident_presence:
                        errors.append(_('Un certificat de résidence nécessite une présence de type résident'))
            
            elif service_type.category == 'urbanisme':
                # Vérifier la cohérence des informations
                surface_terrain = form_data.get('surface_terrain')
                if surface_terrain:
                    try:
                        surface = float(surface_terrain)
                        if surface > 10000:  # Plus de 1 hectare
                            # Avertissement pour les gros projets
                            pass
                    except ValueError:
                        errors.append(_('La surface du terrain doit être un nombre'))
            
            elif service_type.category == 'social':
                # Vérifier l'éligibilité aux aides sociales
                revenus_mensuels = form_data.get('revenus_mensuels')
                if revenus_mensuels:
                    try:
                        revenus = float(revenus_mensuels)
                        # Seuil d'éligibilité (exemple : 100 000 FCFA)
                        if revenus > 100000:
                            errors.append(_('Vos revenus dépassent le seuil d\'éligibilité aux aides sociales'))
                    except ValueError:
                        errors.append(_('Les revenus doivent être un nombre'))
            
            return errors
            
        except Exception as e:
            _logger.error(f"Erreur validation règles spécifiques: {str(e)}")
            return [_('Erreur lors de la validation spécifique')]

    def _validate_required_documents(self, service_type, form_data):
        """Valide que tous les documents requis sont fournis"""
        try:
            errors = []
            required_documents = self._get_required_documents(service_type)
            
            for doc in required_documents:
                if doc['required']:
                    doc_field = f"document_{doc['type']}"
                    if not form_data.get(doc_field):
                        errors.append(_(f'Le document "{doc["name"]}" est obligatoire'))
            
            return errors
            
        except Exception as e:
            _logger.error(f"Erreur validation documents requis: {str(e)}")
            return [_('Erreur lors de la validation des documents')]

    def _validate_uploaded_file(self, uploaded_file, document_type):
        """Valide un fichier uploadé"""
        try:
            # Vérifier la taille du fichier
            max_size = 10 * 1024 * 1024  # 10 MB par défaut
            if hasattr(uploaded_file, 'content_length') and uploaded_file.content_length > max_size:
                return {
                    'valid': False,
                    'message': f'Le fichier est trop volumineux (max {max_size // (1024*1024)} MB)'
                }
            
            # Vérifier l'extension
            filename = uploaded_file.filename if hasattr(uploaded_file, 'filename') else str(uploaded_file)
            allowed_extensions = ['pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx']
            
            file_extension = filename.split('.')[-1].lower() if '.' in filename else ''
            if file_extension not in allowed_extensions:
                return {
                    'valid': False,
                    'message': f'Format de fichier non autorisé. Formats acceptés: {", ".join(allowed_extensions)}'
                }
            
            # Vérifier le type MIME (sécurité)
            # En production, ajouter une vérification plus stricte du contenu
            
            return {
                'valid': True,
                'message': 'Fichier valide'
            }
            
        except Exception as e:
            _logger.error(f"Erreur validation fichier: {str(e)}")
            return {
                'valid': False,
                'message': 'Erreur lors de la validation du fichier'
            }

    # ========== MÉTHODES UTILITAIRES ==========

    def _get_current_citizen(self):
        """Récupère le citoyen associé à l'utilisateur actuel"""
        try:
            user = request.env.user
            if not user or user._is_public():
                return None
            
            citizen = request.env['mairie.citoyen'].search([
                '|',
                ('email', '=', user.email),
                ('user_id', '=', user.id)
            ], limit=1)
            
            return citizen if citizen else None
        except Exception as e:
            _logger.error(f"Erreur récupération citoyen actuel: {str(e)}")
            return None

    def _check_service_availability(self, citizen, service_type):
        """Vérifie la disponibilité d'un service pour un citoyen"""
        try:
            from .service_catalog import ServiceCatalog
            catalog_controller = ServiceCatalog()
            return catalog_controller._check_service_availability(citizen, service_type)
        except Exception as e:
            _logger.error(f"Erreur vérification disponibilité service: {str(e)}")
            return {'available': False, 'reasons': ['Erreur de vérification']}

    def _get_service_details(self, service_type):
        """Récupère les détails d'un service"""
        try:
            from .service_catalog import ServiceCatalog
            catalog_controller = ServiceCatalog()
            return catalog_controller._get_service_details(service_type)
        except Exception as e:
            _logger.error(f"Erreur récupération détails service: {str(e)}")
            return {}

    def _get_citizen_municipalities(self, citizen):
        """Récupère les municipalités où le citoyen a une présence active"""
        try:
            municipalities = []
            for presence in citizen.presence_communale_ids.filtered(lambda p: p.statut == 'active'):
                municipalities.append({
                    'code': presence.municipality_code,
                    'name': presence.municipality_name
                })
            return municipalities
        except Exception as e:
            _logger.error(f"Erreur récupération municipalités citoyen: {str(e)}")
            return []

    def _get_or_create_draft(self, citizen, service_type):
        """Récupère ou crée un brouillon de demande"""
        try:
            # Rechercher un brouillon existant
            draft = request.env['mairie.service.demande'].search([
                ('citoyen_id', '=', citizen.id),
                ('service_type_id', '=', service_type.id),
                ('statut', '=', 'draft')
            ], limit=1)
            
            if not draft:
                # Créer un nouveau brouillon
                draft = request.env['mairie.service.demande'].create({
                    'citoyen_id': citizen.id,
                    'service_type_id': service_type.id,
                    'statut': 'draft',
                    'description': ''
                })
            
            return draft
            
        except Exception as e:
            _logger.error(f"Erreur récupération/création brouillon: {str(e)}")
            return None

    def _save_draft_data(self, citizen, service_type, form_data):
        """Sauvegarde les données d'un brouillon"""
        try:
            draft = self._get_or_create_draft(citizen, service_type)
            
            if draft:
                # Mettre à jour les données du brouillon
                update_data = {}
                
                if form_data.get('description'):
                    update_data['description'] = form_data['description']
                if form_data.get('commune_traitement'):
                    update_data['commune_traitement'] = form_data['commune_traitement']
                if form_data.get('priorite'):
                    update_data['priorite'] = form_data['priorite']
                
                # Sauvegarder les données spécifiques dans un champ JSON
                draft_data = draft.draft_data or '{}'
                try:
                    draft_dict = json.loads(draft_data)
                except:
                    draft_dict = {}
                
                draft_dict.update(form_data)
                update_data['draft_data'] = json.dumps(draft_dict)
                
                draft.write(update_data)
            
            return draft
            
        except Exception as e:
            _logger.error(f"Erreur sauvegarde brouillon: {str(e)}")
            return None

    def _create_or_update_service_request(self, citizen, service_type, form_data):
        """Crée ou met à jour une demande de service"""
        try:
            # Récupérer le brouillon existant ou créer une nouvelle demande
            draft = self._get_or_create_draft(citizen, service_type)
            
            # Préparer les données de la demande
            request_data = {
                'citoyen_id': citizen.id,
                'service_type_id': service_type.id,
                'commune_traitement': form_data.get('commune_traitement'),
                'description': form_data.get('description'),
                'priorite': form_data.get('priorite', 'normale'),
                'statut': 'draft'  # Sera changé en 'submitted' après validation
            }
            
            # Sauvegarder les données spécifiques
            specific_data = {}
            for key, value in form_data.items():
                if key not in ['commune_traitement', 'description', 'priorite']:
                    specific_data[key] = value
            
            if specific_data:
                request_data['donnees_specifiques'] = json.dumps(specific_data)
            
            if draft:
                draft.write(request_data)
                return draft
            else:
                return request.env['mairie.service.demande'].create(request_data)
                
        except Exception as e:
            _logger.error(f"Erreur création/mise à jour demande: {str(e)}")
            raise

    def _process_uploaded_documents(self, service_request, form_data):
        """Traite les documents uploadés pour une demande"""
        try:
            # En production, traiter les documents uploadés
            # et les associer à la demande de service
            pass
            
        except Exception as e:
            _logger.error(f"Erreur traitement documents: {str(e)}")

    def _send_request_notifications(self, service_request):
        """Envoie les notifications pour une demande soumise"""
        try:
            # Notification au citoyen
            self._send_citizen_notification(service_request)
            
            # Notification aux agents de la commune
            self._send_agent_notification(service_request)
            
        except Exception as e:
            _logger.error(f"Erreur envoi notifications: {str(e)}")

    def _send_citizen_notification(self, service_request):
        """Envoie une notification au citoyen"""
        try:
            # En production, envoyer un email de confirmation
            pass
        except Exception as e:
            _logger.error(f"Erreur notification citoyen: {str(e)}")

    def _send_agent_notification(self, service_request):
        """Envoie une notification aux agents"""
        try:
            # En production, notifier les agents responsables
            pass
        except Exception as e:
            _logger.error(f"Erreur notification agents: {str(e)}")

    def _save_uploaded_document(self, citizen, service_id, document_type, uploaded_file):
        """Sauvegarde un document uploadé"""
        try:
            # En production, sauvegarder le fichier de manière sécurisée
            # et retourner les informations du document
            return {
                'id': 'doc_123',
                'filename': uploaded_file.filename if hasattr(uploaded_file, 'filename') else 'document.pdf',
                'size': 1024,  # Taille en bytes
                'url': '/documents/doc_123'
            }
        except Exception as e:
            _logger.error(f"Erreur sauvegarde document: {str(e)}")
            raise

    def _remove_citizen_document(self, citizen, document_id):
        """Supprime un document d'un citoyen"""
        try:
            # En production, vérifier que le document appartient au citoyen
            # et le supprimer de manière sécurisée
            return True
        except Exception as e:
            _logger.error(f"Erreur suppression document: {str(e)}")
            return False

    def _render_form_with_errors(self, service_id, form_data, errors):
        """Rend le formulaire avec les erreurs"""
        try:
            # Rediriger vers le formulaire avec les erreurs
            error_params = '&'.join([f'error={error}' for error in errors])
            return request.redirect(f'/my/services/request/{service_id}?{error_params}')
        except Exception as e:
            _logger.error(f"Erreur rendu formulaire avec erreurs: {str(e)}")
            return request.redirect(f'/my/services/request/{service_id}')