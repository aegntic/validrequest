# reCONTACT API Integration Cookbook

## Table of Contents
1. [Quick Start Guide](#quick-start-guide)
2. [Authentication](#authentication)
3. [Core API Endpoints](#core-api-endpoints)
4. [WebSocket Integration](#websocket-integration)
5. [SDK Examples](#sdk-examples)
6. [CRM Integrations](#crm-integrations)
7. [Webhook Implementation](#webhook-implementation)
8. [Rate Limiting & Best Practices](#rate-limiting--best-practices)
9. [Error Handling](#error-handling)
10. [Advanced Patterns](#advanced-patterns)

## 1. Quick Start Guide

### Getting Your API Key
```bash
# 1. Sign up at https://app.recontact.com
# 2. Navigate to Settings > API Keys
# 3. Click "Create New API Key"
# 4. Copy your key (shown only once)
```

### First API Call
```bash
# Basic search
curl -X POST https://api.recontact.com/v1/search \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "john.doe@example.com",
    "deep_search": false
  }'
```

### Response Format
```json
{
  "status": "success",
  "data": {
    "full_name": "John Doe",
    "email_addresses": ["john.doe@example.com", "jdoe@company.com"],
    "phone_numbers": ["+1-555-123-4567"],
    "social_profiles": {
      "linkedin": "https://linkedin.com/in/johndoe",
      "twitter": "https://twitter.com/johndoe"
    },
    "confidence_score": 0.92,
    "sources": ["email_pattern", "social_media", "public_records"]
  },
  "search_time": 2.34,
  "credits_used": 1
}
```

## 2. Authentication

### API Key Authentication
```python
# Python
import requests

headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
}

response = requests.post(
    "https://api.recontact.com/v1/search",
    headers=headers,
    json={"query": "john@example.com"}
)
```

```javascript
// JavaScript/Node.js
const axios = require('axios');

const client = axios.create({
  baseURL: 'https://api.recontact.com/v1',
  headers: {
    'Authorization': 'Bearer YOUR_API_KEY',
    'Content-Type': 'application/json'
  }
});

const search = async (query) => {
  const response = await client.post('/search', { query });
  return response.data;
};
```

### OAuth 2.0 (Enterprise)
```python
# OAuth flow for enterprise customers
from authlib.integrations.requests_client import OAuth2Session

client = OAuth2Session(
    client_id='YOUR_CLIENT_ID',
    client_secret='YOUR_CLIENT_SECRET',
    redirect_uri='https://yourapp.com/callback'
)

# Get authorization URL
authorization_url, state = client.create_authorization_url(
    'https://api.recontact.com/oauth/authorize'
)

# After user authorizes, exchange code for token
token = client.fetch_token(
    'https://api.recontact.com/oauth/token',
    authorization_response=callback_url
)
```

## 3. Core API Endpoints

### 3.1 Single Search
```python
# Python implementation
import requests
from typing import Dict, Optional

class RloveUtionClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.recontact.com/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def search(
        self, 
        query: str, 
        query_type: Optional[str] = None,
        deep_search: bool = False
    ) -> Dict:
        """
        Search for contact information.
        
        Args:
            query: Search query (name, email, phone, etc.)
            query_type: Type hint ('name', 'email', 'phone', 'social')
            deep_search: Enable comprehensive search (uses more credits)
        
        Returns:
            Dictionary containing search results
        """
        payload = {
            "query": query,
            "deep_search": deep_search
        }
        
        if query_type:
            payload["query_type"] = query_type
        
        response = requests.post(
            f"{self.base_url}/search",
            headers=self.headers,
            json=payload
        )
        
        response.raise_for_status()
        return response.json()

# Usage
client = RloveUtionClient("YOUR_API_KEY")
result = client.search("john.doe@example.com", deep_search=True)
print(f"Found: {result['data']['full_name']}")
```

### 3.2 Bulk Search
```javascript
// Node.js implementation
class RloveUtionClient {
  constructor(apiKey) {
    this.apiKey = apiKey;
    this.baseURL = 'https://api.recontact.com/v1';
  }
  
  async bulkSearch(queries, options = {}) {
    const response = await fetch(`${this.baseURL}/bulk-search`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        queries,
        deep_search: options.deepSearch || false,
        webhook_url: options.webhookUrl
      })
    });
    
    if (!response.ok) {
      throw new Error(`API Error: ${response.statusText}`);
    }
    
    return response.json();
  }
  
  async getBulkResults(jobId) {
    const response = await fetch(
      `${this.baseURL}/bulk-search/${jobId}`,
      {
        headers: {
          'Authorization': `Bearer ${this.apiKey}`
        }
      }
    );
    
    return response.json();
  }
}

// Usage
const client = new RloveUtionClient('YOUR_API_KEY');

// Submit bulk search
const job = await client.bulkSearch([
  'john@example.com',
  'jane.smith@company.com',
  'Mike Johnson'
], {
  deepSearch: true,
  webhookUrl: 'https://yourapp.com/webhook'
});

console.log(`Job ID: ${job.job_id}`);

// Poll for results
const results = await client.getBulkResults(job.job_id);
```

### 3.3 Export Results
```ruby
# Ruby implementation
require 'net/http'
require 'json'

class RloveUtionClient
  def initialize(api_key)
    @api_key = api_key
    @base_uri = URI('https://api.recontact.com/v1')
  end
  
  def export_results(search_ids, format = 'csv')
    uri = URI.join(@base_uri, 'export')
    
    request = Net::HTTP::Post.new(uri)
    request['Authorization'] = "Bearer #{@api_key}"
    request['Content-Type'] = 'application/json'
    
    request.body = {
      search_ids: search_ids,
      format: format,
      include_metadata: true
    }.to_json
    
    response = Net::HTTP.start(uri.hostname, uri.port, use_ssl: true) do |http|
      http.request(request)
    end
    
    case response
    when Net::HTTPSuccess
      JSON.parse(response.body)
    else
      raise "Export failed: #{response.code} #{response.message}"
    end
  end
end

# Usage
client = RloveUtionClient.new('YOUR_API_KEY')
export = client.export_results(['search-id-1', 'search-id-2'], 'xlsx')
puts "Download URL: #{export['download_url']}"
```

## 4. WebSocket Integration

### 4.1 Real-time Search Updates
```javascript
// JavaScript WebSocket client
class RloveUtionWebSocket {
  constructor(apiKey) {
    this.apiKey = apiKey;
    this.ws = null;
    this.reconnectAttempts = 0;
  }
  
  connect() {
    this.ws = new WebSocket(
      `wss://api.recontact.com/v1/ws?token=${this.apiKey}`
    );
    
    this.ws.onopen = () => {
      console.log('Connected to RloveUtion WebSocket');
      this.reconnectAttempts = 0;
    };
    
    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      this.handleMessage(data);
    };
    
    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
    
    this.ws.onclose = () => {
      console.log('WebSocket disconnected');
      this.reconnect();
    };
  }
  
  reconnect() {
    if (this.reconnectAttempts < 5) {
      this.reconnectAttempts++;
      const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 30000);
      
      setTimeout(() => {
        console.log(`Reconnecting... (attempt ${this.reconnectAttempts})`);
        this.connect();
      }, delay);
    }
  }
  
  search(query, options = {}) {
    if (this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        type: 'search',
        query,
        ...options
      }));
    } else {
      throw new Error('WebSocket not connected');
    }
  }
  
  handleMessage(data) {
    switch (data.event) {
      case 'search.progress':
        console.log(`Search progress: ${data.progress * 100}%`);
        break;
        
      case 'search.result':
        console.log('Partial result:', data.result);
        break;
        
      case 'search.complete':
        console.log('Search complete:', data.results);
        break;
        
      case 'error':
        console.error('Search error:', data.message);
        break;
    }
  }
}

// Usage
const ws = new RloveUtionWebSocket('YOUR_API_KEY');
ws.connect();

// Perform real-time search
ws.search('john@example.com', { deep_search: true });
```

### 4.2 Python WebSocket Client
```python
import asyncio
import websockets
import json

class RloveUtionWebSocket:
    def __init__(self, api_key):
        self.api_key = api_key
        self.uri = f"wss://api.recontact.com/v1/ws?token={api_key}"
    
    async def connect(self):
        async with websockets.connect(self.uri) as websocket:
            # Send search request
            await websocket.send(json.dumps({
                "type": "search",
                "query": "john@example.com",
                "deep_search": True
            }))
            
            # Listen for updates
            async for message in websocket:
                data = json.loads(message)
                await self.handle_message(data)
    
    async def handle_message(self, data):
        event = data.get("event")
        
        if event == "search.progress":
            print(f"Progress: {data['progress'] * 100:.0f}%")
        
        elif event == "search.result":
            print(f"Found: {data['result']['type']} - {data['result']['value']}")
        
        elif event == "search.complete":
            print(f"Search complete! Total results: {len(data['results'])}")
            print(f"Confidence: {data['confidence_score']:.2%}")
        
        elif event == "error":
            print(f"Error: {data['message']}")

# Usage
async def main():
    client = RloveUtionWebSocket("YOUR_API_KEY")
    await client.connect()

asyncio.run(main())
```

## 5. SDK Examples

### 5.1 Official Python SDK
```python
# Installation: pip install recontactical-remix

from recontactical import Client, SearchOptions

# Initialize client
client = Client(api_key="YOUR_API_KEY")

# Simple search
result = client.search("john@example.com")

# Advanced search with options
options = SearchOptions(
    deep_search=True,
    include_social=True,
    verify_emails=True,
    confidence_threshold=0.8
)

result = client.search("John Doe", options=options)

# Bulk search with progress callback
def progress_callback(completed, total):
    print(f"Progress: {completed}/{total}")

results = client.bulk_search(
    ["john@example.com", "jane@company.com"],
    callback=progress_callback
)

# Export results
export_url = client.export_results(
    search_ids=[r.id for r in results],
    format="xlsx"
)
```

### 5.2 JavaScript/TypeScript SDK
```typescript
// Installation: npm install @recontactical/client

import { RloveUtionClient, SearchOptions } from '@recontactical/client';

// Initialize client
const client = new RloveUtionClient({
  apiKey: process.env.RECONTACTICAL_API_KEY
});

// TypeScript interfaces
interface SearchResult {
  fullName: string;
  emailAddresses: string[];
  phoneNumbers: string[];
  socialProfiles: Record<string, string>;
  confidenceScore: number;
}

// Async/await search
async function findContact(query: string): Promise<SearchResult> {
  try {
    const result = await client.search(query, {
      deepSearch: true,
      includeMetadata: true
    });
    
    return result.data;
  } catch (error) {
    console.error('Search failed:', error);
    throw error;
  }
}

// Streaming search with real-time updates
client.streamSearch('john@example.com')
  .on('progress', (progress) => {
    console.log(`Progress: ${progress}%`);
  })
  .on('result', (result) => {
    console.log('Found:', result);
  })
  .on('complete', (data) => {
    console.log('Search complete:', data);
  })
  .on('error', (error) => {
    console.error('Error:', error);
  });
```

## 6. CRM Integrations

### 6.1 Salesforce Integration
```apex
// Salesforce Apex Class
public class RloveUtionIntegration {
    private static final String API_KEY = 'YOUR_API_KEY';
    private static final String BASE_URL = 'https://api.recontact.com/v1';
    
    @future(callout=true)
    public static void enrichContact(Id contactId) {
        Contact con = [
            SELECT Email, FirstName, LastName 
            FROM Contact 
            WHERE Id = :contactId
        ];
        
        if (con.Email != null) {
            HttpRequest req = new HttpRequest();
            req.setEndpoint(BASE_URL + '/search');
            req.setMethod('POST');
            req.setHeader('Authorization', 'Bearer ' + API_KEY);
            req.setHeader('Content-Type', 'application/json');
            
            Map<String, Object> payload = new Map<String, Object>{
                'query' => con.Email,
                'deep_search' => true
            };
            
            req.setBody(JSON.serialize(payload));
            
            Http http = new Http();
            HttpResponse res = http.send(req);
            
            if (res.getStatusCode() == 200) {
                Map<String, Object> result = (Map<String, Object>) 
                    JSON.deserializeUntyped(res.getBody());
                
                updateContactWithResults(contactId, result);
            }
        }
    }
    
    private static void updateContactWithResults(
        Id contactId, 
        Map<String, Object> results
    ) {
        Map<String, Object> data = (Map<String, Object>) results.get('data');
        
        Contact con = new Contact(Id = contactId);
        
        // Update phone if found
        List<Object> phones = (List<Object>) data.get('phone_numbers');
        if (phones != null && !phones.isEmpty()) {
            con.Phone = (String) phones[0];
        }
        
        // Update LinkedIn
        Map<String, Object> social = (Map<String, Object>) 
            data.get('social_profiles');
        if (social != null && social.containsKey('linkedin')) {
            con.LinkedIn_URL__c = (String) social.get('linkedin');
        }
        
        // Update confidence score
        con.Data_Quality_Score__c = 
            (Decimal) data.get('confidence_score') * 100;
        
        update con;
    }
}

// Trigger to auto-enrich new contacts
trigger ContactEnrichment on Contact (after insert) {
    for (Contact con : Trigger.new) {
        if (con.Email != null) {
            RloveUtionIntegration.enrichContact(con.Id);
        }
    }
}
```

### 6.2 HubSpot Integration
```javascript
// HubSpot Private App
const hubspot = require('@hubspot/api-client');
const axios = require('axios');

class RloveUtionHubSpotIntegration {
  constructor(hubspotApiKey, rloveUtionApiKey) {
    this.hubspotClient = new hubspot.Client({ 
      apiKey: hubspotApiKey 
    });
    this.rloveUtionApiKey = rloveUtionApiKey;
  }
  
  async enrichContact(contactId) {
    try {
      // Get contact from HubSpot
      const contact = await this.hubspotClient.crm.contacts.basicApi.getById(
        contactId,
        ['email', 'firstname', 'lastname']
      );
      
      if (contact.properties.email) {
        // Search with RloveUtion
        const enrichmentData = await this.searchRloveUtion(
          contact.properties.email
        );
        
        // Update HubSpot contact
        await this.updateHubSpotContact(contactId, enrichmentData);
      }
    } catch (error) {
      console.error('Enrichment failed:', error);
    }
  }
  
  async searchRloveUtion(email) {
    const response = await axios.post(
      'https://api.recontact.com/v1/search',
      { query: email, deep_search: true },
      {
        headers: {
          'Authorization': `Bearer ${this.rloveUtionApiKey}`,
          'Content-Type': 'application/json'
        }
      }
    );
    
    return response.data.data;
  }
  
  async updateHubSpotContact(contactId, data) {
    const properties = {};
    
    // Map RloveUtion data to HubSpot properties
    if (data.phone_numbers && data.phone_numbers[0]) {
      properties.phone = data.phone_numbers[0];
    }
    
    if (data.social_profiles) {
      if (data.social_profiles.linkedin) {
        properties.linkedinbio = data.social_profiles.linkedin;
      }
      if (data.social_profiles.twitter) {
        properties.twitterhandle = data.social_profiles.twitter
          .replace('https://twitter.com/', '@');
      }
    }
    
    if (data.company) {
      properties.company = data.company;
    }
    
    if (data.job_title) {
      properties.jobtitle = data.job_title;
    }
    
    // Add enrichment metadata
    properties.recontactical_confidence = Math.round(data.confidence_score * 100);
    properties.recontactical_enriched = new Date().toISOString();
    
    // Update contact
    await this.hubspotClient.crm.contacts.basicApi.update(
      contactId,
      { properties }
    );
  }
}

// Webhook handler for new contacts
app.post('/webhook/hubspot/contact-created', async (req, res) => {
  const contactId = req.body.objectId;
  
  const integration = new RloveUtionHubSpotIntegration(
    process.env.HUBSPOT_API_KEY,
    process.env.RECONTACTICAL_API_KEY
  );
  
  await integration.enrichContact(contactId);
  
  res.status(200).send('OK');
});
```

### 6.3 Pipedrive Integration
```php
<?php
// Pipedrive PHP Integration

class RloveUtionPipedriveIntegration {
    private $pipedriveApiKey;
    private $rloveUtionApiKey;
    private $pipedriveBaseUrl = 'https://api.pipedrive.com/v1';
    private $rloveUtionBaseUrl = 'https://api.recontact.com/v1';
    
    public function __construct($pipedriveKey, $rloveUtionKey) {
        $this->pipedriveApiKey = $pipedriveKey;
        $this->rloveUtionApiKey = $rloveUtionKey;
    }
    
    public function enrichPerson($personId) {
        // Get person from Pipedrive
        $person = $this->getPipedrivePerson($personId);
        
        if (!empty($person['email'][0]['value'])) {
            // Search with RloveUtion
            $enrichmentData = $this->searchRloveUtion(
                $person['email'][0]['value']
            );
            
            // Update Pipedrive person
            $this->updatePipedrivePerson($personId, $enrichmentData);
        }
    }
    
    private function getPipedrivePerson($personId) {
        $url = "{$this->pipedriveBaseUrl}/persons/{$personId}?" . 
               "api_token={$this->pipedriveApiKey}";
        
        $response = file_get_contents($url);
        $data = json_decode($response, true);
        
        return $data['data'];
    }
    
    private function searchRloveUtion($email) {
        $ch = curl_init("{$this->rloveUtionBaseUrl}/search");
        
        curl_setopt_array($ch, [
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_POST => true,
            CURLOPT_HTTPHEADER => [
                "Authorization: Bearer {$this->rloveUtionApiKey}",
                "Content-Type: application/json"
            ],
            CURLOPT_POSTFIELDS => json_encode([
                'query' => $email,
                'deep_search' => true
            ])
        ]);
        
        $response = curl_exec($ch);
        curl_close($ch);
        
        $data = json_decode($response, true);
        return $data['data'];
    }
    
    private function updatePipedrivePerson($personId, $data) {
        $updateData = [];
        
        // Map phone numbers
        if (!empty($data['phone_numbers'])) {
            $updateData['phone'] = [[
                'value' => $data['phone_numbers'][0],
                'primary' => true
            ]];
        }
        
        // Add custom fields
        $customFields = [
            'linkedin_url' => $data['social_profiles']['linkedin'] ?? null,
            'twitter_handle' => $data['social_profiles']['twitter'] ?? null,
            'confidence_score' => round($data['confidence_score'] * 100)
        ];
        
        foreach ($customFields as $field => $value) {
            if ($value !== null) {
                $fieldId = $this->getCustomFieldId($field);
                $updateData[$fieldId] = $value;
            }
        }
        
        // Update person
        $url = "{$this->pipedriveBaseUrl}/persons/{$personId}?" . 
               "api_token={$this->pipedriveApiKey}";
        
        $ch = curl_init($url);
        curl_setopt_array($ch, [
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_CUSTOMREQUEST => 'PUT',
            CURLOPT_HTTPHEADER => ['Content-Type: application/json'],
            CURLOPT_POSTFIELDS => json_encode($updateData)
        ]);
        
        $response = curl_exec($ch);
        curl_close($ch);
        
        return json_decode($response, true);
    }
    
    private function getCustomFieldId($fieldName) {
        // Map field names to Pipedrive custom field IDs
        $fieldMap = [
            'linkedin_url' => '12345',
            'twitter_handle' => '12346',
            'confidence_score' => '12347'
        ];
        
        return $fieldMap[$fieldName] ?? $fieldName;
    }
}

// Usage in webhook
$integration = new RloveUtionPipedriveIntegration(
    $_ENV['PIPEDRIVE_API_KEY'],
    $_ENV['RECONTACTICAL_API_KEY']
);

$integration->enrichPerson($_POST['current']['id']);
```

## 7. Webhook Implementation

### 7.1 Webhook Configuration
```python
# Flask webhook receiver
from flask import Flask, request, jsonify
import hmac
import hashlib

app = Flask(__name__)
WEBHOOK_SECRET = "your_webhook_secret"

def verify_webhook_signature(payload, signature):
    """Verify webhook came from RloveUtion."""
    expected = hmac.new(
        WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(expected, signature)

@app.route('/webhook/recontactical', methods=['POST'])
def handle_webhook():
    # Verify signature
    signature = request.headers.get('X-RloveUtion-Signature')
    if not verify_webhook_signature(request.data, signature):
        return jsonify({'error': 'Invalid signature'}), 401
    
    # Process webhook
    data = request.json
    event_type = data.get('event')
    
    if event_type == 'search.completed':
        handle_search_completed(data['payload'])
    elif event_type == 'bulk_search.completed':
        handle_bulk_search_completed(data['payload'])
    elif event_type == 'export.ready':
        handle_export_ready(data['payload'])
    
    return jsonify({'status': 'ok'}), 200

def handle_search_completed(payload):
    """Process completed search."""
    search_id = payload['search_id']
    results = payload['results']
    
    # Update your database
    print(f"Search {search_id} completed with {len(results)} results")
    
def handle_bulk_search_completed(payload):
    """Process completed bulk search."""
    job_id = payload['job_id']
    total_searches = payload['total_searches']
    completed = payload['completed']
    
    print(f"Bulk job {job_id}: {completed}/{total_searches} completed")
    
def handle_export_ready(payload):
    """Process export ready notification."""
    export_id = payload['export_id']
    download_url = payload['download_url']
    expires_at = payload['expires_at']
    
    print(f"Export {export_id} ready: {download_url}")
```

### 7.2 Webhook Retry Logic
```javascript
// Node.js webhook with retry handling
const express = require('express');
const crypto = require('crypto');

const app = express();
app.use(express.raw({ type: 'application/json' }));

// Webhook queue for retry logic
const webhookQueue = [];

app.post('/webhook/recontactical', (req, res) => {
  // Verify signature
  const signature = req.headers['x-recontactical-signature'];
  const expectedSignature = crypto
    .createHmac('sha256', process.env.WEBHOOK_SECRET)
    .update(req.body)
    .digest('hex');
  
  if (signature !== expectedSignature) {
    return res.status(401).json({ error: 'Invalid signature' });
  }
  
  const data = JSON.parse(req.body);
  
  // Add to queue for processing
  webhookQueue.push({
    id: data.id,
    event: data.event,
    payload: data.payload,
    attempts: 0,
    receivedAt: new Date()
  });
  
  // Acknowledge receipt immediately
  res.status(200).json({ status: 'queued' });
});

// Process webhook queue
async function processWebhookQueue() {
  while (webhookQueue.length > 0) {
    const webhook = webhookQueue.shift();
    
    try {
      await processWebhook(webhook);
    } catch (error) {
      webhook.attempts++;
      
      if (webhook.attempts < 3) {
        // Retry with exponential backoff
        const delay = Math.pow(2, webhook.attempts) * 1000;
        setTimeout(() => {
          webhookQueue.push(webhook);
        }, delay);
      } else {
        console.error(`Failed to process webhook ${webhook.id} after 3 attempts`);
        // Send to dead letter queue or alert
      }
    }
  }
}

async function processWebhook(webhook) {
  switch (webhook.event) {
    case 'search.completed':
      await handleSearchCompleted(webhook.payload);
      break;
    case 'bulk_search.completed':
      await handleBulkSearchCompleted(webhook.payload);
      break;
    default:
      console.log(`Unknown event type: ${webhook.event}`);
  }
}

// Run queue processor
setInterval(processWebhookQueue, 1000);
```

## 8. Rate Limiting & Best Practices

### 8.1 Rate Limit Handling
```python
import time
from typing import Optional, Dict, Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

class RateLimitedClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.recontact.com/v1"
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=3,
            status_forcelist=[429, 500, 502, 503, 504],
            method_whitelist=["HEAD", "GET", "PUT", "DELETE", "OPTIONS", "TRACE", "POST"],
            backoff_factor=1
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session = requests.Session()
        self.session.mount("https://", adapter)
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        })
        
        # Rate limit tracking
        self.rate_limit_remaining = None
        self.rate_limit_reset = None
    
    def _make_request(
        self, 
        method: str, 
        endpoint: str, 
        **kwargs
    ) -> Dict[str, Any]:
        """Make request with rate limit handling."""
        # Check if we should wait
        if self.rate_limit_remaining == 0 and self.rate_limit_reset:
            wait_time = self.rate_limit_reset - time.time()
            if wait_time > 0:
                print(f"Rate limit reached. Waiting {wait_time:.1f}s...")
                time.sleep(wait_time)
        
        url = f"{self.base_url}{endpoint}"
        response = self.session.request(method, url, **kwargs)
        
        # Update rate limit info
        self.rate_limit_remaining = int(
            response.headers.get('X-RateLimit-Remaining', 1000)
        )
        self.rate_limit_reset = int(
            response.headers.get('X-RateLimit-Reset', 0)
        )
        
        # Handle rate limit exceeded
        if response.status_code == 429:
            retry_after = int(response.headers.get('Retry-After', 60))
            print(f"Rate limit exceeded. Retrying after {retry_after}s...")
            time.sleep(retry_after)
            return self._make_request(method, endpoint, **kwargs)
        
        response.raise_for_status()
        return response.json()
    
    def search(self, query: str, **options) -> Dict[str, Any]:
        """Search with automatic rate limit handling."""
        return self._make_request(
            'POST',
            '/search',
            json={'query': query, **options}
        )
    
    def bulk_search_with_throttling(
        self, 
        queries: list, 
        batch_size: int = 50
    ) -> list:
        """Bulk search with automatic batching and throttling."""
        results = []
        
        for i in range(0, len(queries), batch_size):
            batch = queries[i:i + batch_size]
            
            print(f"Processing batch {i//batch_size + 1}/{len(queries)//batch_size + 1}")
            
            response = self._make_request(
                'POST',
                '/bulk-search',
                json={'queries': batch}
            )
            
            results.extend(response['results'])
            
            # Adaptive delay based on remaining rate limit
            if self.rate_limit_remaining < 100:
                delay = 1.0
            elif self.rate_limit_remaining < 500:
                delay = 0.5
            else:
                delay = 0.1
            
            time.sleep(delay)
        
        return results
```

### 8.2 Caching Strategy
```javascript
// Redis caching layer
const Redis = require('redis');
const crypto = require('crypto');

class CachedRloveUtionClient {
  constructor(apiKey, redisUrl) {
    this.apiKey = apiKey;
    this.baseURL = 'https://api.recontact.com/v1';
    this.redis = Redis.createClient({ url: redisUrl });
    this.redis.connect();
    this.cacheTTL = 3600; // 1 hour
  }
  
  generateCacheKey(query, options = {}) {
    const data = JSON.stringify({ query, ...options });
    return `recontactical:${crypto.createHash('md5').update(data).digest('hex')}`;
  }
  
  async search(query, options = {}) {
    const cacheKey = this.generateCacheKey(query, options);
    
    // Check cache first
    const cached = await this.redis.get(cacheKey);
    if (cached) {
      console.log('Cache hit:', cacheKey);
      return {
        ...JSON.parse(cached),
        cached: true
      };
    }
    
    // Make API request
    console.log('Cache miss:', cacheKey);
    const response = await fetch(`${this.baseURL}/search`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ query, ...options })
    });
    
    if (!response.ok) {
      throw new Error(`API Error: ${response.statusText}`);
    }
    
    const result = await response.json();
    
    // Cache successful results
    if (result.status === 'success') {
      await this.redis.setex(
        cacheKey,
        this.cacheTTL,
        JSON.stringify(result)
      );
    }
    
    return { ...result, cached: false };
  }
  
  async invalidateCache(query, options = {}) {
    const cacheKey = this.generateCacheKey(query, options);
    await this.redis.del(cacheKey);
  }
  
  async warmCache(queries) {
    console.log(`Warming cache with ${queries.length} queries...`);
    
    const promises = queries.map(query => 
      this.search(query).catch(err => 
        console.error(`Failed to warm cache for ${query}:`, err)
      )
    );
    
    await Promise.all(promises);
    console.log('Cache warming complete');
  }
}

// Usage with cache warming
const client = new CachedRloveUtionClient(
  process.env.RECONTACTICAL_API_KEY,
  process.env.REDIS_URL
);

// Warm cache with common queries
await client.warmCache([
  'john@example.com',
  'jane.smith@company.com',
  'sales@startup.io'
]);
```

## 9. Error Handling

### 9.1 Comprehensive Error Handling
```python
from enum import Enum
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class RloveUtionError(Exception):
    """Base exception for RloveUtion API errors."""
    pass

class AuthenticationError(RloveUtionError):
    """API key is invalid or missing."""
    pass

class RateLimitError(RloveUtionError):
    """Rate limit exceeded."""
    def __init__(self, message, retry_after=None):
        super().__init__(message)
        self.retry_after = retry_after

class ValidationError(RloveUtionError):
    """Invalid request parameters."""
    pass

class NotFoundError(RloveUtionError):
    """Resource not found."""
    pass

class ServerError(RloveUtionError):
    """Server error occurred."""
    pass

class ErrorHandler:
    @staticmethod
    def handle_api_error(response):
        """Handle API response errors."""
        status_code = response.status_code
        
        try:
            error_data = response.json()
            message = error_data.get('message', 'Unknown error')
            error_code = error_data.get('code')
        except:
            message = response.text or 'Unknown error'
            error_code = None
        
        if status_code == 401:
            raise AuthenticationError(message)
        
        elif status_code == 429:
            retry_after = response.headers.get('Retry-After')
            raise RateLimitError(message, retry_after)
        
        elif status_code == 400:
            raise ValidationError(message)
        
        elif status_code == 404:
            raise NotFoundError(message)
        
        elif status_code >= 500:
            raise ServerError(f"Server error {status_code}: {message}")
        
        else:
            raise RloveUtionError(f"API error {status_code}: {message}")

# Usage with proper error handling
class RobustClient:
    def __init__(self, api_key: str, max_retries: int = 3):
        self.api_key = api_key
        self.max_retries = max_retries
        self.base_url = "https://api.recontact.com/v1"
    
    def search(self, query: str, **options) -> Optional[dict]:
        """Search with comprehensive error handling."""
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    f"{self.base_url}/search",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={"query": query, **options}
                )
                
                if response.ok:
                    return response.json()
                
                ErrorHandler.handle_api_error(response)
                
            except RateLimitError as e:
                if attempt < self.max_retries - 1:
                    wait_time = int(e.retry_after or 60)
                    logger.warning(
                        f"Rate limit hit. Waiting {wait_time}s before retry..."
                    )
                    time.sleep(wait_time)
                else:
                    raise
            
            except ServerError as e:
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.warning(
                        f"Server error. Retrying in {wait_time}s..."
                    )
                    time.sleep(wait_time)
                else:
                    raise
            
            except AuthenticationError:
                logger.error("Authentication failed. Check API key.")
                raise
            
            except ValidationError as e:
                logger.error(f"Invalid request: {e}")
                raise
            
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(1)
                else:
                    raise
        
        return None
```

### 9.2 Circuit Breaker Pattern
```javascript
// Circuit breaker implementation
class CircuitBreaker {
  constructor(options = {}) {
    this.failureThreshold = options.failureThreshold || 5;
    this.cooldownPeriod = options.cooldownPeriod || 60000; // 1 minute
    this.requestTimeout = options.requestTimeout || 10000; // 10 seconds
    
    this.state = 'CLOSED'; // CLOSED, OPEN, HALF_OPEN
    this.failures = 0;
    this.nextAttempt = Date.now();
  }
  
  async call(asyncFunction) {
    if (this.state === 'OPEN') {
      if (Date.now() < this.nextAttempt) {
        throw new Error('Circuit breaker is OPEN');
      }
      this.state = 'HALF_OPEN';
    }
    
    try {
      const result = await this.timeout(asyncFunction(), this.requestTimeout);
      this.onSuccess();
      return result;
    } catch (error) {
      this.onFailure();
      throw error;
    }
  }
  
  onSuccess() {
    this.failures = 0;
    this.state = 'CLOSED';
  }
  
  onFailure() {
    this.failures++;
    if (this.failures >= this.failureThreshold) {
      this.state = 'OPEN';
      this.nextAttempt = Date.now() + this.cooldownPeriod;
      console.log(`Circuit breaker opened. Will retry at ${new Date(this.nextAttempt)}`);
    }
  }
  
  timeout(promise, ms) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        reject(new Error('Request timeout'));
      }, ms);
      
      promise
        .then(value => {
          clearTimeout(timer);
          resolve(value);
        })
        .catch(error => {
          clearTimeout(timer);
          reject(error);
        });
    });
  }
}

// Usage with circuit breaker
class ResilientClient {
  constructor(apiKey) {
    this.apiKey = apiKey;
    this.circuitBreaker = new CircuitBreaker({
      failureThreshold: 3,
      cooldownPeriod: 30000
    });
  }
  
  async search(query) {
    return this.circuitBreaker.call(async () => {
      const response = await fetch('https://api.recontact.com/v1/search', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${this.apiKey}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ query })
      });
      
      if (!response.ok) {
        throw new Error(`API Error: ${response.status}`);
      }
      
      return response.json();
    });
  }
}
```

## 10. Advanced Patterns

### 10.1 Parallel Processing with Connection Pooling
```python
import asyncio
import aiohttp
from typing import List, Dict
import time

class AsyncBulkProcessor:
    def __init__(self, api_key: str, max_concurrent: int = 10):
        self.api_key = api_key
        self.base_url = "https://api.recontact.com/v1"
        self.max_concurrent = max_concurrent
        self.semaphore = asyncio.Semaphore(max_concurrent)
        
    async def process_batch(
        self, 
        queries: List[str], 
        progress_callback=None
    ) -> List[Dict]:
        """Process queries in parallel with connection pooling."""
        connector = aiohttp.TCPConnector(limit=100, limit_per_host=30)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(
            connector=connector,
            timeout=timeout
        ) as session:
            tasks = [
                self._search_with_semaphore(session, query, idx, len(queries), progress_callback)
                for idx, query in enumerate(queries)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            processed_results = []
            for query, result in zip(queries, results):
                if isinstance(result, Exception):
                    processed_results.append({
                        'query': query,
                        'status': 'error',
                        'error': str(result)
                    })
                else:
                    processed_results.append(result)
            
            return processed_results
    
    async def _search_with_semaphore(
        self, 
        session, 
        query, 
        idx, 
        total,
        progress_callback
    ):
        """Search with semaphore for rate limiting."""
        async with self.semaphore:
            result = await self._search(session, query)
            
            if progress_callback:
                progress_callback(idx + 1, total)
            
            return result
    
    async def _search(self, session, query):
        """Execute single search."""
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        async with session.post(
            f'{self.base_url}/search',
            headers=headers,
            json={'query': query}
        ) as response:
            if response.status == 200:
                return await response.json()
            else:
                text = await response.text()
                raise Exception(f"API Error {response.status}: {text}")

# Usage
async def main():
    processor = AsyncBulkProcessor('YOUR_API_KEY', max_concurrent=20)
    
    queries = [f"user{i}@example.com" for i in range(1000)]
    
    def progress(completed, total):
        print(f"Progress: {completed}/{total} ({completed/total*100:.1f}%)")
    
    start = time.time()
    results = await processor.process_batch(queries, progress)
    duration = time.time() - start
    
    print(f"Processed {len(queries)} queries in {duration:.2f}s")
    print(f"Rate: {len(queries)/duration:.1f} queries/second")

asyncio.run(main())
```

### 10.2 Event-Driven Architecture
```javascript
// Event-driven integration with RxJS
const { Subject, from, merge } = require('rxjs');
const { 
  mergeMap, 
  retry, 
  catchError, 
  tap, 
  bufferTime,
  filter 
} = require('rxjs/operators');

class EventDrivenClient {
  constructor(apiKey) {
    this.apiKey = apiKey;
    this.searchSubject = new Subject();
    this.resultSubject = new Subject();
    this.errorSubject = new Subject();
    
    this.setupPipeline();
  }
  
  setupPipeline() {
    // Process searches in batches
    this.searchSubject.pipe(
      bufferTime(1000, null, 50), // Buffer for 1s or 50 items
      filter(batch => batch.length > 0),
      mergeMap(batch => this.processBatch(batch), 5), // 5 concurrent batches
      retry(3),
      catchError(error => {
        this.errorSubject.next(error);
        return [];
      })
    ).subscribe(results => {
      results.forEach(result => this.resultSubject.next(result));
    });
  }
  
  async processBatch(queries) {
    console.log(`Processing batch of ${queries.length} queries`);
    
    const response = await fetch('https://api.recontact.com/v1/bulk-search', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ queries: queries.map(q => q.query) })
    });
    
    const data = await response.json();
    
    // Map results back to original query objects
    return data.results.map((result, idx) => ({
      ...result,
      metadata: queries[idx].metadata
    }));
  }
  
  search(query, metadata = {}) {
    this.searchSubject.next({ query, metadata });
  }
  
  onResult(callback) {
    return this.resultSubject.subscribe(callback);
  }
  
  onError(callback) {
    return this.errorSubject.subscribe(callback);
  }
}

// Usage with event streams
const client = new EventDrivenClient('YOUR_API_KEY');

// Subscribe to results
const resultSub = client.onResult(result => {
  console.log('Result:', result);
  // Update UI, save to database, etc.
});

// Subscribe to errors
const errorSub = client.onError(error => {
  console.error('Error:', error);
  // Handle errors, retry logic, etc.
});

// Send searches (automatically batched)
for (let i = 0; i < 1000; i++) {
  client.search(`user${i}@example.com`, { userId: i });
}

// Cleanup when done
setTimeout(() => {
  resultSub.unsubscribe();
  errorSub.unsubscribe();
}, 60000);
```

### 10.3 GraphQL Integration Layer
```graphql
# GraphQL schema for RloveUtion API
type Query {
  search(query: String!, options: SearchOptions): SearchResult!
  bulkSearch(queries: [String!]!, options: SearchOptions): BulkSearchResult!
  searchHistory(limit: Int, offset: Int): SearchHistoryResult!
  usage: UsageStats!
}

type Mutation {
  createExport(searchIds: [ID!]!, format: ExportFormat!): Export!
  deleteSearchHistory(searchIds: [ID!]!): DeleteResult!
}

type Subscription {
  searchProgress(searchId: ID!): SearchProgress!
}

input SearchOptions {
  deepSearch: Boolean
  includeSocial: Boolean
  verifyEmails: Boolean
  confidenceThreshold: Float
}

type SearchResult {
  id: ID!
  query: String!
  status: SearchStatus!
  data: ContactData
  searchTime: Float!
  creditsUsed: Int!
  cached: Boolean!
}

type ContactData {
  fullName: String
  emailAddresses: [String!]!
  phoneNumbers: [String!]!
  socialProfiles: [SocialProfile!]!
  company: String
  jobTitle: String
  location: String
  confidenceScore: Float!
  sources: [String!]!
}

type SocialProfile {
  platform: String!
  url: String!
  username: String
  verified: Boolean!
}

enum SearchStatus {
  PENDING
  PROCESSING
  COMPLETED
  FAILED
}

enum ExportFormat {
  JSON
  CSV
  XLSX
  PDF
}
```

```javascript
// GraphQL resolver implementation
const { GraphQLServer } = require('graphql-yoga');
const RloveUtionClient = require('./client');

const typeDefs = `... schema from above ...`;

const resolvers = {
  Query: {
    search: async (_, { query, options }, { client }) => {
      const result = await client.search(query, options);
      return {
        id: result.search_id,
        query,
        status: 'COMPLETED',
        data: mapToGraphQLFormat(result.data),
        searchTime: result.search_time,
        creditsUsed: result.credits_used,
        cached: result.cached
      };
    },
    
    bulkSearch: async (_, { queries, options }, { client }) => {
      const job = await client.bulkSearch(queries, options);
      return {
        jobId: job.job_id,
        status: job.status,
        total: queries.length,
        completed: 0
      };
    },
    
    searchHistory: async (_, { limit, offset }, { client }) => {
      return client.getSearchHistory({ limit, offset });
    },
    
    usage: async (_, __, { client }) => {
      return client.getUsageStats();
    }
  },
  
  Mutation: {
    createExport: async (_, { searchIds, format }, { client }) => {
      const result = await client.createExport(searchIds, format);
      return {
        id: result.export_id,
        format,
        status: 'PROCESSING',
        downloadUrl: null
      };
    }
  },
  
  Subscription: {
    searchProgress: {
      subscribe: async (_, { searchId }, { client, pubsub }) => {
        const channel = `search_progress_${searchId}`;
        
        // Set up WebSocket listener
        client.onSearchProgress(searchId, (progress) => {
          pubsub.publish(channel, { searchProgress: progress });
        });
        
        return pubsub.asyncIterator(channel);
      }
    }
  }
};

// Create GraphQL server
const server = new GraphQLServer({
  typeDefs,
  resolvers,
  context: ({ request }) => ({
    client: new RloveUtionClient(request.headers.authorization),
    pubsub: new PubSub()
  })
});

server.start(() => console.log('GraphQL server running on port 4000'));
```

## Best Practices Summary

1. **Always implement retry logic** with exponential backoff
2. **Cache results** to reduce API calls and improve performance
3. **Use bulk endpoints** for processing multiple queries
4. **Handle rate limits gracefully** with queuing and delays
5. **Implement circuit breakers** for resilience
6. **Use webhooks** for async operations instead of polling
7. **Validate inputs** before sending to API
8. **Log all API interactions** for debugging
9. **Monitor API usage** to optimize costs
10. **Keep API keys secure** and rotate regularly