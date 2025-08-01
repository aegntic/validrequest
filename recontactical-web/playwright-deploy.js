const { chromium } = require('playwright');

async function deployToVercel() {
  console.log('🚀 Starting Vercel deployment with Playwright...');
  
  // Launch browser
  const browser = await chromium.launch({
    headless: false, // Show browser window
    args: ['--display=:1'] // Use display :1
  });
  
  const context = await browser.newContext();
  const page = await context.newPage();
  
  try {
    // Navigate to Vercel
    console.log('📍 Navigating to Vercel...');
    await page.goto('https://vercel.com/new', { waitUntil: 'networkidle' });
    
    // Take initial screenshot
    await page.screenshot({ path: '/tmp/vercel_playwright_1.png' });
    console.log('📸 Screenshot: /tmp/vercel_playwright_1.png');
    
    // Check if login is needed
    const loginButton = await page.$('button:has-text("Login"), a:has-text("Login")');
    if (loginButton) {
      console.log('🔐 Login required. Please login manually.');
      console.log('   1. Click Login');
      console.log('   2. Choose your login method');
      console.log('   3. Complete authentication');
      
      // Wait for login (give user time to login)
      console.log('⏳ Waiting 30 seconds for login...');
      await page.waitForTimeout(30000);
      
      // Check if we're back on the new project page
      await page.goto('https://vercel.com/new', { waitUntil: 'networkidle' });
    }
    
    // Click on "Import Git Repository"
    console.log('📦 Clicking Import Git Repository...');
    await page.click('text=Import Git Repository');
    await page.waitForTimeout(2000);
    
    // Enter repository URL
    console.log('🔗 Entering repository URL...');
    const urlInput = await page.$('input[placeholder*="github"], input[placeholder*="repository"], input[type="url"]');
    if (urlInput) {
      await urlInput.fill('https://github.com/aegntic/reCONTACTICAL');
      await page.screenshot({ path: '/tmp/vercel_playwright_2.png' });
      console.log('📸 Screenshot: /tmp/vercel_playwright_2.png');
    }
    
    // Click Import/Continue
    console.log('➡️ Clicking Import...');
    await page.click('button:has-text("Import"), button:has-text("Continue")');
    await page.waitForTimeout(5000);
    
    // Wait for configuration page
    console.log('⚙️ Waiting for configuration...');
    await page.screenshot({ path: '/tmp/vercel_playwright_3.png' });
    console.log('📸 Screenshot: /tmp/vercel_playwright_3.png');
    
    // Click Deploy
    console.log('🚀 Clicking Deploy...');
    const deployButton = await page.$('button:has-text("Deploy")');
    if (deployButton) {
      await deployButton.click();
      console.log('✅ Deployment initiated!');
      
      // Wait for deployment to start
      await page.waitForTimeout(10000);
      await page.screenshot({ path: '/tmp/vercel_playwright_final.png' });
      console.log('📸 Final screenshot: /tmp/vercel_playwright_final.png');
      
      console.log('\n🎉 Deployment in progress!');
      console.log('🌐 Your site will be available at:');
      console.log('   https://recontactical.vercel.app');
      console.log('   or check the deployment URL in Vercel dashboard');
    }
    
  } catch (error) {
    console.error('❌ Error:', error.message);
    await page.screenshot({ path: '/tmp/vercel_playwright_error.png' });
    console.log('📸 Error screenshot: /tmp/vercel_playwright_error.png');
  }
  
  // Keep browser open to see result
  console.log('\n📋 Browser will remain open. Close it manually when done.');
}

// Run deployment
deployToVercel().catch(console.error);