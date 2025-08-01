// OSINT Search Logic for reconTACT

export async function performOSINTSearch(query, deepSearch, env) {
  const startTime = Date.now();
  
  // Detect query type
  const searchType = detectSearchType(query);
  
  // Initialize results
  const results = {
    query,
    search_type: searchType,
    timestamp: new Date().toISOString(),
    execution_time: 0,
    confidence_score: 0,
    data: {
      names: [],
      emails: [],
      phones: [],
      social_profiles: [],
      addresses: [],
      companies: [],
      websites: [],
      additional_info: {}
    }
  };
  
  try {
    // Run different search strategies based on query type
    switch (searchType) {
      case 'email':
        await searchByEmail(query, results, env, deepSearch);
        break;
      case 'phone':
        await searchByPhone(query, results, env, deepSearch);
        break;
      case 'linkedin':
        await searchByLinkedIn(query, results, env, deepSearch);
        break;
      case 'name':
        await searchByName(query, results, env, deepSearch);
        break;
      default:
        await searchMixed(query, results, env, deepSearch);
    }
    
    // Calculate confidence score
    results.confidence_score = calculateConfidence(results.data);
    
  } catch (error) {
    console.error('OSINT search error:', error);
    results.error = error.message;
  }
  
  results.execution_time = Date.now() - startTime;
  return results;
}

function detectSearchType(query) {
  const cleaned = query.trim().toLowerCase();
  
  // Email detection
  if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(cleaned)) {
    return 'email';
  }
  
  // Phone detection (various formats)
  if (/^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{4,6}$/im.test(cleaned)) {
    return 'phone';
  }
  
  // LinkedIn URL detection
  if (cleaned.includes('linkedin.com/in/')) {
    return 'linkedin';
  }
  
  // Name detection (two or more words)
  if (/^[a-z]+\s+[a-z]+/i.test(query.trim()) && query.split(' ').length >= 2) {
    return 'name';
  }
  
  return 'mixed';
}

async function searchByEmail(email, results, env, deepSearch) {
  results.data.emails.push(email);
  
  // Extract domain
  const domain = email.split('@')[1];
  const username = email.split('@')[0];
  
  // Basic info from email
  results.data.additional_info.email_provider = domain;
  results.data.additional_info.username = username;
  
  // Use external APIs (configure these in env vars)
  const searches = [];
  
  // Hunter.io email verification
  if (env.HUNTER_API_KEY) {
    searches.push(
      fetch(`https://api.hunter.io/v2/email-verifier?email=${email}&api_key=${env.HUNTER_API_KEY}`)
        .then(r => r.json())
        .then(data => {
          if (data.data) {
            results.data.additional_info.email_valid = data.data.status === 'valid';
            results.data.additional_info.email_disposable = data.data.disposable;
            if (data.data.first_name) results.data.names.push(`${data.data.first_name} ${data.data.last_name}`);
          }
        })
        .catch(err => console.error('Hunter.io error:', err))
    );
  }
  
  // Clearbit person lookup
  if (env.CLEARBIT_API_KEY) {
    searches.push(
      fetch(`https://person.clearbit.com/v2/people/find?email=${email}`, {
        headers: { 'Authorization': `Bearer ${env.CLEARBIT_API_KEY}` }
      })
        .then(r => r.json())
        .then(data => {
          if (data.person) {
            if (data.person.name?.fullName) results.data.names.push(data.person.name.fullName);
            if (data.person.location) results.data.addresses.push(data.person.location);
            if (data.person.employment?.name) results.data.companies.push(data.person.employment.name);
            
            // Social profiles
            Object.entries(data.person).forEach(([key, value]) => {
              if (key.includes('twitter') || key.includes('linkedin') || key.includes('facebook')) {
                results.data.social_profiles.push({ platform: key, url: value });
              }
            });
          }
        })
        .catch(err => console.error('Clearbit error:', err))
    );
  }
  
  await Promise.all(searches);
  
  // Email permutations for deep search
  if (deepSearch) {
    const permutations = generateEmailPermutations(username, domain);
    results.data.additional_info.email_permutations = permutations;
  }
}

async function searchByPhone(phone, results, env, deepSearch) {
  // Normalize phone number
  const normalized = phone.replace(/\D/g, '');
  results.data.phones.push(phone);
  
  // NumVerify API for phone validation
  if (env.NUMVERIFY_API_KEY) {
    try {
      const response = await fetch(
        `http://apilayer.net/api/validate?access_key=${env.NUMVERIFY_API_KEY}&number=${normalized}`
      );
      const data = await response.json();
      
      if (data.valid) {
        results.data.additional_info.phone_valid = true;
        results.data.additional_info.phone_country = data.country_name;
        results.data.additional_info.phone_carrier = data.carrier;
        results.data.additional_info.phone_type = data.line_type;
      }
    } catch (err) {
      console.error('NumVerify error:', err);
    }
  }
}

async function searchByLinkedIn(url, results, env, deepSearch) {
  // Extract LinkedIn username
  const match = url.match(/linkedin\.com\/in\/([^\/]+)/);
  if (match) {
    const username = match[1];
    results.data.social_profiles.push({
      platform: 'linkedin',
      url: url,
      username: username
    });
    
    // Use username for further searches
    if (deepSearch) {
      await searchByName(username.replace(/-/g, ' '), results, env, false);
    }
  }
}

async function searchByName(name, results, env, deepSearch) {
  results.data.names.push(name);
  
  // Generate email permutations
  const nameParts = name.toLowerCase().split(' ');
  const commonDomains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com'];
  const emailGuesses = [];
  
  if (nameParts.length >= 2) {
    const first = nameParts[0];
    const last = nameParts[nameParts.length - 1];
    
    commonDomains.forEach(domain => {
      emailGuesses.push(`${first}.${last}@${domain}`);
      emailGuesses.push(`${first}${last}@${domain}`);
      emailGuesses.push(`${first.charAt(0)}${last}@${domain}`);
      emailGuesses.push(`${first}@${domain}`);
    });
  }
  
  results.data.additional_info.email_guesses = emailGuesses;
  
  // Social media username guesses
  const usernameGuesses = [];
  if (nameParts.length >= 2) {
    const first = nameParts[0];
    const last = nameParts[nameParts.length - 1];
    
    usernameGuesses.push(first + last);
    usernameGuesses.push(first + '.' + last);
    usernameGuesses.push(first + '_' + last);
    usernameGuesses.push(first.charAt(0) + last);
  }
  
  results.data.additional_info.username_guesses = usernameGuesses;
}

async function searchMixed(query, results, env, deepSearch) {
  // Try multiple search strategies
  await searchByName(query, results, env, deepSearch);
}

function calculateConfidence(data) {
  let score = 0;
  let factors = 0;
  
  // Names found
  if (data.names.length > 0) {
    score += 0.3;
    factors++;
  }
  
  // Emails found
  if (data.emails.length > 0) {
    score += 0.3;
    factors++;
  }
  
  // Phone numbers found
  if (data.phones.length > 0) {
    score += 0.2;
    factors++;
  }
  
  // Social profiles found
  if (data.social_profiles.length > 0) {
    score += 0.2;
    factors++;
  }
  
  // Additional info
  if (Object.keys(data.additional_info).length > 3) {
    score += 0.1;
  }
  
  return Math.min(score, 1.0);
}

function generateEmailPermutations(username, domain) {
  const permutations = [];
  
  // Common variations
  const variations = [
    username,
    username.replace(/[._-]/g, ''),
    username.replace(/[0-9]/g, ''),
  ];
  
  // Add number variations
  for (let i = 1; i <= 99; i++) {
    variations.push(username + i);
  }
  
  // Add year variations
  const currentYear = new Date().getFullYear();
  for (let year = currentYear - 30; year <= currentYear; year++) {
    variations.push(username + year);
    variations.push(username + (year % 100));
  }
  
  // Create emails
  variations.forEach(v => {
    if (v && v.length > 0) {
      permutations.push(`${v}@${domain}`);
    }
  });
  
  return [...new Set(permutations)].slice(0, 50); // Limit to 50 unique
}

export { detectSearchType };