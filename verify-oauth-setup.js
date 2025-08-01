#!/usr/bin/env node

/**
 * OAuth Setup Verification Script for recontactical-supabase
 * Run this script after obtaining OAuth credentials to verify setup
 */

const https = require('https');
const fs = require('fs');
const path = require('path');

// Load environment variables
require('dotenv').config();

const CONFIG = {
    supabaseUrl: process.env.SUPABASE_URL || 'https://ydzspkchmpfmyofrgwqz.supabase.co',
    callbackUrl: process.env.CALLBACK_URL || 'https://ydzspkchmpfmyofrgwqz.supabase.co/auth/v1/callback',
    google: {
        clientId: process.env.GOOGLE_CLIENT_ID,
        clientSecret: process.env.GOOGLE_CLIENT_SECRET
    },
    github: {
        clientId: process.env.GITHUB_CLIENT_ID,
        clientSecret: process.env.GITHUB_CLIENT_SECRET
    },
    linkedin: {
        clientId: process.env.LINKEDIN_CLIENT_ID,
        clientSecret: process.env.LINKEDIN_CLIENT_SECRET
    }
};

function checkEnvironmentVariables() {
    console.log('🔍 Checking environment variables...\n');
    
    const required = [
        'GOOGLE_CLIENT_ID', 'GOOGLE_CLIENT_SECRET',
        'GITHUB_CLIENT_ID', 'GITHUB_CLIENT_SECRET', 
        'LINKEDIN_CLIENT_ID', 'LINKEDIN_CLIENT_SECRET'
    ];
    
    const missing = required.filter(key => !process.env[key]);
    
    if (missing.length > 0) {
        console.error('❌ Missing environment variables:');
        missing.forEach(key => console.error(`   - ${key}`));
        console.error('\n💡 Create a .env file with your OAuth credentials');
        return false;
    }
    
    console.log('✅ All required environment variables found\n');
    return true;
}

function validateCredentialFormat() {
    console.log('🔍 Validating credential formats...\n');
    
    const validations = [
        {
            name: 'Google Client ID',
            value: CONFIG.google.clientId,
            pattern: /^\d+-[a-zA-Z0-9_]+\.apps\.googleusercontent\.com$/,
            example: '123456789-abcdef.apps.googleusercontent.com'
        },
        {
            name: 'GitHub Client ID', 
            value: CONFIG.github.clientId,
            pattern: /^[a-f0-9]{20}$/,
            example: '20-character hexadecimal string'
        },
        {
            name: 'LinkedIn Client ID',
            value: CONFIG.linkedin.clientId, 
            pattern: /^[a-zA-Z0-9]{14}$/,
            example: '14-character alphanumeric string'
        }
    ];
    
    let allValid = true;
    
    validations.forEach(validation => {
        if (!validation.value) {
            console.error(`❌ ${validation.name}: Not provided`);
            allValid = false;
        } else if (!validation.pattern.test(validation.value)) {
            console.error(`❌ ${validation.name}: Invalid format`);
            console.error(`   Expected: ${validation.example}`);
            console.error(`   Got: ${validation.value}`);
            allValid = false;
        } else {
            console.log(`✅ ${validation.name}: Valid format`);
        }
    });
    
    console.log('');
    return allValid;
}

function generateOAuthUrls() {
    console.log('🔗 Generated OAuth URLs for testing:\n');
    
    const urls = {
        google: `https://accounts.google.com/oauth/authorize?client_id=${CONFIG.google.clientId}&redirect_uri=${encodeURIComponent(CONFIG.callbackUrl)}&scope=openid%20email%20profile&response_type=code&state=google`,
        
        github: `https://github.com/login/oauth/authorize?client_id=${CONFIG.github.clientId}&redirect_uri=${encodeURIComponent(CONFIG.callbackUrl)}&scope=user:email&state=github`,
        
        linkedin: `https://www.linkedin.com/oauth/v2/authorization?client_id=${CONFIG.linkedin.clientId}&redirect_uri=${encodeURIComponent(CONFIG.callbackUrl)}&scope=openid%20profile%20email&response_type=code&state=linkedin`
    };
    
    Object.entries(urls).forEach(([provider, url]) => {
        console.log(`${provider.toUpperCase()}:`);
        console.log(`${url}\n`);
    });
}

async function testSupabaseConnection() {
    console.log('🔍 Testing Supabase connection...\n');
    
    return new Promise((resolve) => {
        const url = `${CONFIG.supabaseUrl}/rest/v1/`;
        
        https.get(url, (res) => {
            if (res.statusCode === 200) {
                console.log('✅ Supabase URL is accessible');
            } else {
                console.log(`⚠️  Supabase returned status code: ${res.statusCode}`);
            }
            resolve();
        }).on('error', (err) => {
            console.error('❌ Failed to connect to Supabase:', err.message);
            resolve();
        });
    });
}

function generateSupabaseConfig() {
    console.log('📋 Supabase Provider Configuration:\n');
    
    const providers = [
        {
            name: 'Google',
            config: {
                clientId: CONFIG.google.clientId,
                clientSecret: CONFIG.google.clientSecret,
                redirectUrl: CONFIG.callbackUrl
            }
        },
        {
            name: 'GitHub', 
            config: {
                clientId: CONFIG.github.clientId,
                clientSecret: CONFIG.github.clientSecret,
                redirectUrl: CONFIG.callbackUrl
            }
        },
        {
            name: 'LinkedIn',
            config: {
                clientId: CONFIG.linkedin.clientId,
                clientSecret: CONFIG.linkedin.clientSecret,
                redirectUrl: CONFIG.callbackUrl
            }
        }
    ];
    
    providers.forEach(provider => {
        console.log(`${provider.name}:`);
        console.log(`  Client ID: ${provider.config.clientId}`);
        console.log(`  Client Secret: ${provider.config.clientSecret.replace(/./g, '*')}`);
        console.log(`  Redirect URL: ${provider.config.redirectUrl}\n`);
    });
}

async function main() {
    console.log('🚀 OAuth Setup Verification for recontactical-supabase\n');
    console.log('='x60 + '\n');
    
    // Check if .env file exists
    if (!fs.existsSync('.env')) {
        console.error('❌ .env file not found');
        console.error('💡 Copy oauth-credentials-template.env to .env and fill in your credentials\n');
        return;
    }
    
    // Run all checks
    const hasEnvVars = checkEnvironmentVariables();
    if (!hasEnvVars) return;
    
    const validFormats = validateCredentialFormat();
    
    await testSupabaseConnection();
    console.log('');
    
    generateOAuthUrls();
    generateSupabaseConfig();
    
    // Final summary
    console.log('='x60);
    if (validFormats) {
        console.log('🎉 OAuth setup verification completed successfully!');
        console.log('');
        console.log('📝 Next steps:');
        console.log('1. Configure these credentials in your Supabase dashboard');
        console.log('2. Test each OAuth provider using the generated URLs above');
        console.log('3. Verify that authentication callbacks work correctly');
    } else {
        console.log('⚠️  Some issues found with OAuth credentials');
        console.log('🔧 Please fix the credential format issues and run again');
    }
    console.log('='x60);
}

// Run the verification
main().catch(console.error);