#!/bin/bash

echo "Setting up Supabase Authentication for reCONTACT"
echo "=============================================="

# Project details
PROJECT_ID="ydzspkchmpfmyofrgwqz"
PROJECT_URL="https://ydzspkchmpfmyofrgwqz.supabase.co"
ANON_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlkenNwa2NobXBmbXlvZnJnd3F6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM2OTM2MDIsImV4cCI6MjA2OTI2OTYwMn0.6iwyyPaykqDu90ZnHdPWDR62bGyyfvjd1gS1lW8Hu_E"

echo ""
echo "Project ID: $PROJECT_ID"
echo "Project URL: $PROJECT_URL"
echo ""

# Instructions for manual setup
cat << EOF
To complete the authentication setup:

1. Go to Supabase Dashboard:
   https://supabase.com/dashboard/project/$PROJECT_ID/auth/providers

2. Enable the following providers:
   - Email/Password (already enabled by default)
   - GitHub OAuth
   - Google OAuth
   - LinkedIn OAuth (optional)

3. For GitHub OAuth:
   - Go to GitHub Settings > Developer settings > OAuth Apps
   - Create a new OAuth App with:
     - Application name: reCONTACT
     - Homepage URL: http://localhost:3000
     - Authorization callback URL: $PROJECT_URL/auth/v1/callback
   - Copy the Client ID and Client Secret to Supabase

4. For Google OAuth:
   - Go to Google Cloud Console
   - Create a new project or select existing
   - Enable Google+ API
   - Create OAuth 2.0 credentials:
     - Authorized JavaScript origins: http://localhost:3000
     - Authorized redirect URIs: $PROJECT_URL/auth/v1/callback
   - Copy the Client ID and Client Secret to Supabase

5. Update Auth Settings in Supabase:
   - Site URL: http://localhost:3000
   - Redirect URLs: http://localhost:3000/auth/callback

6. Database Schema Setup:
   Run the following SQL in Supabase SQL Editor:

   -- Create profiles table
   CREATE TABLE IF NOT EXISTS public.profiles (
     id UUID REFERENCES auth.users ON DELETE CASCADE PRIMARY KEY,
     email TEXT UNIQUE NOT NULL,
     full_name TEXT,
     avatar_url TEXT,
     created_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('utc'::text, NOW()) NOT NULL,
     updated_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('utc'::text, NOW()) NOT NULL
   );

   -- Create RLS policies
   ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;

   CREATE POLICY "Public profiles are viewable by everyone" 
   ON public.profiles FOR SELECT 
   USING (true);

   CREATE POLICY "Users can insert their own profile" 
   ON public.profiles FOR INSERT 
   WITH CHECK (auth.uid() = id);

   CREATE POLICY "Users can update own profile" 
   ON public.profiles FOR UPDATE 
   USING (auth.uid() = id);

   -- Create function to handle new user creation
   CREATE OR REPLACE FUNCTION public.handle_new_user()
   RETURNS TRIGGER AS $$
   BEGIN
     INSERT INTO public.profiles (id, email, full_name, avatar_url)
     VALUES (
       new.id, 
       new.email,
       new.raw_user_meta_data->>'full_name',
       new.raw_user_meta_data->>'avatar_url'
     );
     RETURN new;
   END;
   $$ LANGUAGE plpgsql SECURITY DEFINER;

   -- Create trigger for new user creation
   CREATE OR REPLACE TRIGGER on_auth_user_created
     AFTER INSERT ON auth.users
     FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

   -- Create search_history table
   CREATE TABLE IF NOT EXISTS public.search_history (
     id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
     user_id UUID REFERENCES auth.users ON DELETE CASCADE NOT NULL,
     query TEXT NOT NULL,
     results JSONB NOT NULL DEFAULT '{}',
     created_at TIMESTAMP WITH TIME ZONE DEFAULT TIMEZONE('utc'::text, NOW()) NOT NULL
   );

   -- Create RLS policies for search_history
   ALTER TABLE public.search_history ENABLE ROW LEVEL SECURITY;

   CREATE POLICY "Users can view own search history" 
   ON public.search_history FOR SELECT 
   USING (auth.uid() = user_id);

   CREATE POLICY "Users can insert own search history" 
   ON public.search_history FOR INSERT 
   WITH CHECK (auth.uid() = user_id);

   CREATE POLICY "Users can delete own search history" 
   ON public.search_history FOR DELETE 
   USING (auth.uid() = user_id);

EOF

echo ""
echo "Setup instructions have been generated!"
echo "Please follow the steps above to complete the authentication setup."