// Test authentication against deployed Supabase
const supabaseUrl = 'https://giuyocjmgwzfbkammehu.supabase.co'
const supabaseAnonKey = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImdpdXlvY2ptZ3d6ZmJrYW1tZWh1Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTExOTk3MjIsImV4cCI6MjA2Njc3NTcyMn0.7p1hDET8h3ABpoOle21o1nyUq89lCWacgSz2OKc-xjE'

async function testAuth() {
  console.log('Testing Supabase Authentication...\n');
  
  // Test signup
  console.log('1. Testing signup...');
  const signupResponse = await fetch(`${supabaseUrl}/auth/v1/signup`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'apikey': supabaseAnonKey,
      'Authorization': `Bearer ${supabaseAnonKey}`
    },
    body: JSON.stringify({
      email: 'test@example.com',
      password: 'Test123!@#',
      data: { full_name: 'Test User' }
    })
  });
  
  const signupData = await signupResponse.json();
  console.log('Signup response:', signupResponse.status);
  console.log('Signup data:', JSON.stringify(signupData, null, 2));
  
  // Test signin
  console.log('\n2. Testing signin...');
  const signinResponse = await fetch(`${supabaseUrl}/auth/v1/token?grant_type=password`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'apikey': supabaseAnonKey,
      'Authorization': `Bearer ${supabaseAnonKey}`
    },
    body: JSON.stringify({
      email: 'test@example.com',
      password: 'Test123!@#'
    })
  });
  
  const signinData = await signinResponse.json();
  console.log('Signin response:', signinResponse.status);
  console.log('Signin data:', JSON.stringify(signinData, null, 2));
}

testAuth().catch(console.error);