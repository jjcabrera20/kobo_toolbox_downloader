import requests
import json
import logging
from base64 import b64encode

class KoBoDownloader:
    def __init__(self, kobo_url, username, password):
        """Initialize KoBo downloader for QGIS plugin"""
        self.kobo_url = kobo_url.rstrip('/')
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.session.auth = (username, password)

        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'QGIS-KoBo-Plugin'
        })

    def test_connection(self):
        """Test connection to KoBo server"""
        try:
            url = f"{self.kobo_url}/api/v2/assets/"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return True, "Connection successful"
        except Exception as e:
            return False, f"Connection failed: {str(e)}"

    def get_forms_list(self):
        """Get list of all forms accessible to the user"""
        try:
            url = f"{self.kobo_url}/api/v2/assets/"
            headers = {'X-Requested-With': 'XMLHttpRequest',
                       'Authorization': f'Basic {b64encode(f"{self.username}:{self.password}".encode()).decode()}',
                       'Accept': 'application/json'}
            response = self.session.get(url, headers=headers, allow_redirects=False)

            if response.headers.get('Content-Type') != 'application/json':
                raise Exception(f"Unexpected content type: {response.headers.get('Content-Type')}. Response text: {response.text}")

            forms_data = response.json()
            import logging
            logging.debug(f"Forms data: {forms_data}")
            forms = []

            for form in forms_data.get('results', []):
                if form.get('asset_type') == 'survey':
                    forms.append({
                        'uid': form.get('uid'),
                        'name': form.get('name'),
                        'deployment_active': form.get('deployment__active', False),
                        'submission_count': form.get('deployment__submission_count', 0),
                        'date_created': form.get('date_created'),
                        'date_modified': form.get('date_modified')
                    })

            return forms

        except Exception as e:
            raise Exception(f"Error fetching forms list: {e}")

    def get_form_data(self, form_uid, start_date=None, end_date=None):
        """Download form data"""
        try:
            url = f"{self.kobo_url}/api/v2/assets/{form_uid}/data/"
            params = {'format': 'json'}

            if start_date:
                params['start'] = start_date
            if end_date:
                params['end'] = end_date

            response = self.session.get(url, params=params)
            response.raise_for_status()

            return response.json()

        except Exception as e:
            raise Exception(f"Error downloading form data: {e}")

    def get_edit_url(self, form_uid, instance_id):
        """Get the edit URL for a specific record."""
        try:
            url = f"{self.kobo_url}/api/v2/assets/{form_uid}/data/{instance_id}/enketo/edit/?return_url=false"
            headers = {'Authorization': f'Basic {b64encode(f"{self.username}:{self.password}".encode()).decode()}'}
            response = self.session.get(url, headers=headers)
            response.raise_for_status()
            response = json.loads(response.text)
            # Extract the edit url from the response
            url = response.get('url')
            return url

        except Exception as e:
            raise Exception(f"Error getting edit URL: {e}")