# reCONTACT AI Integration & Custom Prompts

## AI-Enhanced OSINT Features

### 1. Email Pattern Prediction Prompts
```python
# For AI-based email pattern detection
email_pattern_prompt = """
Given the following information:
- First Name: {first_name}
- Last Name: {last_name}
- Company: {company}
- Company Domain: {domain}

Based on common corporate email patterns, generate the 10 most likely email addresses.
Consider patterns like:
- firstname.lastname@domain
- f.lastname@domain
- firstname@domain
- firstnamelastname@domain
- firstname_lastname@domain

Also consider the company's likely email format based on its industry:
- Tech companies often use firstname@
- Traditional corporations use firstname.lastname@
- Startups might use nicknames or firstname only

Output as JSON array of email addresses ordered by likelihood.
"""

# Integration example
async def predict_email_patterns_with_ai(self, first_name: str, last_name: str, company: str, domain: str):
    prompt = email_pattern_prompt.format(
        first_name=first_name,
        last_name=last_name,
        company=company,
        domain=domain
    )
    
    # Call AI service (OpenRouter, Claude, etc.)
    response = await self.ai_client.generate(prompt)
    return json.loads(response)
```

### 2. Social Media Username Generation
```python
social_username_prompt = """
Generate likely social media usernames for:
- Name: {full_name}
- Nickname possibilities: {nicknames}
- Birth year (estimated): {birth_year_range}
- Interests/Keywords: {keywords}

Create username variations considering:
1. Common patterns (name+numbers, name+year)
2. Platform-specific trends:
   - Twitter: often real names or clever handles
   - Instagram: aesthetic variations
   - LinkedIn: professional full names
   - GitHub: technical/coding references

Output 15 variations as JSON with platform suggestions.
"""
```

### 3. Professional Context Enrichment
```python
context_enrichment_prompt = """
Analyze and enrich this professional profile:
- Name: {name}
- Current Title: {title}
- Company: {company}
- Email Domain: {domain}

Infer and provide:
1. Industry sector and specialization
2. Seniority level and years of experience (estimate)
3. Likely previous roles/companies
4. Skills and expertise areas
5. Geographic location (if domain suggests it)
6. Professional interests and focus areas
7. Potential team size or department

Format as structured JSON with confidence scores for each inference.
"""
```

### 4. Data Correlation & Verification
```python
data_verification_prompt = """
Verify and correlate these data points:
{data_points}

For each piece of information:
1. Assess likelihood of accuracy (0-1 score)
2. Identify potential inconsistencies
3. Suggest additional verification steps
4. Flag any privacy or ethical concerns
5. Recommend cross-reference sources

Consider temporal consistency, geographic feasibility, and professional progression patterns.

Output verification report as JSON with recommendations.
"""
```

### 5. OSINT Search Strategy Optimization
```python
search_strategy_prompt = """
Optimize OSINT search strategy for:
- Target: {target_description}
- Available data: {known_data}
- Search objective: {objective}
- Time constraint: {time_limit}

Provide a prioritized search plan including:
1. Primary search queries (exact strings)
2. Boolean search operators to use
3. Recommended OSINT tools and order
4. Data sources to prioritize
5. Red flags to watch for
6. Ethical boundaries to maintain

Format as actionable JSON workflow.
"""
```

## Advanced Integration Examples

### Intelligent Query Expansion
```python
class AIEnhancedOSINT(OSINTEngine):
    async def expand_query_intelligently(self, initial_query: str):
        expansion_prompt = f"""
        Expand this OSINT search query: "{initial_query}"
        
        Provide:
        1. Alternative spellings/variations
        2. Common nicknames or abbreviations
        3. Related terms or associations
        4. Boolean search combinations
        5. Platform-specific search syntax
        
        Output as JSON with 'variations', 'boolean_queries', and 'platform_specific' keys.
        """
        
        expanded = await self.ai_client.generate(expansion_prompt)
        return json.loads(expanded)
```

### Smart Result Ranking
```python
async def rank_results_by_relevance(self, results: List[Dict], target_profile: Dict):
    ranking_prompt = f"""
    Rank these OSINT results by relevance to target profile:
    
    Target: {json.dumps(target_profile)}
    Results: {json.dumps(results)}
    
    Consider:
    - Name similarity (including nicknames)
    - Geographic correlation
    - Professional alignment
    - Temporal consistency
    - Cross-reference validation
    
    Output ranked list with relevance scores (0-1) and reasoning.
    """
    
    ranked = await self.ai_client.generate(ranking_prompt)
    return json.loads(ranked)
```

### Automated Report Generation
```python
report_generation_prompt = """
Generate a professional OSINT report from this data:
{osint_data}

Structure the report with:
1. Executive Summary
   - Key findings
   - Confidence levels
   - Data completeness assessment

2. Verified Information
   - High-confidence data points
   - Cross-validated information
   - Primary source references

3. Probable Information
   - Medium-confidence findings
   - Inference-based data
   - Validation recommendations

4. Digital Footprint Analysis
   - Online presence overview
   - Platform activity patterns
   - Privacy exposure assessment

5. Recommendations
   - Additional search avenues
   - Data verification steps
   - Privacy improvement suggestions

Format in Markdown with clear sections and bullet points.
"""
```

## Custom Claude/GPT Integration

### Setup Context7-Enhanced Prompts
```python
# For Claude API integration
claude_system_prompt = """
You are an OSINT analysis assistant integrated with reCONTACT.
Your role is to:
1. Analyze partial information to infer likely additional data points
2. Generate smart search queries for OSINT tools
3. Verify and correlate discovered information
4. Maintain strict ethical standards and privacy considerations
5. Provide confidence scores for all inferences

Always output structured JSON unless specifically asked for human-readable format.
Never make unfounded assumptions or generate false information.
"""

# API call example
async def analyze_with_claude(self, data: Dict):
    response = await self.claude_client.messages.create(
        model="claude-3-opus-20240229",
        system=claude_system_prompt,
        messages=[{
            "role": "user",
            "content": f"Analyze this OSINT data and suggest enrichments: {json.dumps(data)}"
        }],
        max_tokens=2000
    )
    return json.loads(response.content[0].text)
```

### Multi-Model Consensus
```python
async def multi_model_verification(self, data_point: str):
    """Use multiple AI models for consensus verification"""
    
    models = ["claude-3-opus", "gpt-4", "llama-70b"]
    results = []
    
    verification_prompt = f"""
    Verify this information independently:
    {data_point}
    
    Provide:
    1. Likelihood of accuracy (0-1)
    2. Potential issues or inconsistencies
    3. Suggested verification methods
    
    Output as JSON with 'accuracy_score', 'issues', and 'verification_methods'.
    """
    
    for model in models:
        result = await self.query_model(model, verification_prompt)
        results.append(result)
    
    # Aggregate results
    consensus = self.calculate_consensus(results)
    return consensus
```

## Prompt Engineering Best Practices

### 1. Structured Output Requirements
Always specify exact output format:
```python
output_format = """
{
    "primary_email": "string",
    "email_variations": ["string"],
    "confidence": 0.0-1.0,
    "reasoning": "string",
    "sources": ["string"]
}
"""
```

### 2. Context Injection
Provide relevant context without overwhelming:
```python
context = {
    "search_timestamp": datetime.utcnow().isoformat(),
    "search_location": "US",
    "industry_context": "technology",
    "compliance_requirements": ["GDPR", "CCPA"]
}
```

### 3. Iterative Refinement
```python
async def iterative_search_refinement(self, initial_results: Dict):
    for iteration in range(3):
        refinement_prompt = f"""
        Iteration {iteration + 1}
        Previous results: {json.dumps(initial_results)}
        
        Identify:
        1. Missing critical information
        2. Inconsistencies to resolve
        3. New search angles to explore
        
        Provide 3 specific follow-up queries.
        """
        
        refinements = await self.ai_client.generate(refinement_prompt)
        # Execute refined searches
        initial_results = await self.execute_refined_searches(refinements)
    
    return initial_results
```

## Ethical AI Guidelines

### Privacy-Preserving Prompts
```python
privacy_check_prompt = """
Review this OSINT search plan for privacy concerns:
{search_plan}

Flag any actions that might:
1. Violate reasonable privacy expectations
2. Access non-public information
3. Aggregate data in potentially harmful ways
4. Create security risks for the subject
5. Violate platform Terms of Service

Suggest privacy-preserving alternatives where needed.
"""
```

### Bias Detection
```python
bias_check_prompt = """
Analyze these OSINT results for potential bias:
{results}

Check for:
1. Demographic assumptions
2. Cultural bias in name/username inference
3. Geographic stereotyping
4. Professional bias
5. Confirmation bias in data correlation

Provide bias risk score and mitigation recommendations.
"""
```

## Performance Optimization Prompts

### Batch Processing
```python
batch_analysis_prompt = """
Analyze these {count} profiles efficiently:
{profiles}

For each profile:
1. Extract key identifiers
2. Suggest email patterns
3. Identify cross-profile connections
4. Flag duplicate or related entries

Optimize for processing speed while maintaining accuracy.
Output as JSON array with standardized structure.
"""
```

### Caching Strategy
```python
cache_strategy_prompt = """
Determine optimal caching strategy for:
{data_type}

Consider:
1. Data volatility (how often it changes)
2. Privacy sensitivity
3. Storage requirements
4. Access patterns
5. Compliance requirements

Recommend:
- Cache duration
- Refresh triggers
- Purge conditions
- Storage format
"""
```

## Integration with reCONTACT

### API Endpoint for AI Enhancement
```python
@app.post("/ai-enhance")
async def enhance_with_ai(data: Dict, enhancement_type: str):
    """Enhance OSINT data using AI"""
    
    enhancement_prompts = {
        "email_prediction": email_pattern_prompt,
        "social_expansion": social_username_prompt,
        "context_enrichment": context_enrichment_prompt,
        "verify_correlate": data_verification_prompt,
        "report_generation": report_generation_prompt
    }
    
    prompt = enhancement_prompts.get(enhancement_type)
    if not prompt:
        raise HTTPException(400, "Invalid enhancement type")
    
    enhanced_data = await ai_engine.enhance(data, prompt)
    return {"original": data, "enhanced": enhanced_data}
```

### Real-time AI Assistance
```python
@app.websocket("/ws/ai-assist")
async def ai_assist_websocket(websocket: WebSocket):
    """Real-time AI assistance for OSINT searches"""
    await websocket.accept()
    
    async for message in websocket.iter_text():
        query = json.loads(message)
        
        # Generate suggestions in real-time
        suggestions = await generate_search_suggestions(query)
        await websocket.send_json(suggestions)
```

## Advanced Use Cases

### 1. Executive Protection
```python
exec_protection_prompt = """
Analyze public exposure for executive protection:
{executive_profile}

Identify:
1. Publicly available personal information
2. Patterns that could indicate routines
3. Family member exposure
4. High-risk information disclosures
5. Recommendations for reducing exposure

Maintain strict confidentiality and ethical standards.
"""
```

### 2. Competitive Intelligence
```python
competitive_intel_prompt = """
Analyze competitor's digital footprint:
{company_data}

Extract insights on:
1. Key personnel movements
2. Technology stack indicators
3. Partnership signals
4. Expansion patterns
5. Strategic priorities

Focus only on publicly available information.
Maintain ethical boundaries.
"""
```

### 3. Fraud Detection
```python
fraud_detection_prompt = """
Analyze profile for potential fraud indicators:
{profile_data}

Check for:
1. Inconsistent information patterns
2. Unusual data combinations
3. Timeline impossibilities
4. Geographic inconsistencies
5. Professional claim verification

Provide risk score with supporting evidence.
"""
```

## Monitoring and Optimization

### Performance Metrics
```python
# Track AI enhancement performance
metrics = {
    "ai_accuracy": 0.85,
    "enhancement_time": 1.2,  # seconds
    "cache_hit_rate": 0.65,
    "false_positive_rate": 0.08,
    "user_satisfaction": 0.92
}
```

### Continuous Improvement
```python
improvement_prompt = """
Analyze performance metrics for optimization:
{metrics}

Suggest improvements for:
1. Prompt effectiveness
2. Response accuracy
3. Processing speed
4. Cost optimization
5. User experience

Prioritize by impact and feasibility.
"""
```

This comprehensive prompt guide enables reCONTACT to leverage AI for enhanced OSINT capabilities while maintaining ethical standards and optimal performance.