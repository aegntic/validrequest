'use client';

import { useEffect, useRef } from 'react';
import gsap from 'gsap';

export default function Home() {
  const containerRef = useRef<HTMLDivElement>(null);
  const cursorRef = useRef<HTMLDivElement>(null);
  
  useEffect(() => {
    // Custom cursor
    const cursor = cursorRef.current;
    const moveCursor = (e: MouseEvent) => {
      if (cursor) {
        gsap.to(cursor, {
          x: e.clientX - 10,
          y: e.clientY - 10,
          duration: 0.1,
          ease: "power2.out"
        });
      }
    };
    window.addEventListener('mousemove', moveCursor);

    // Initial animations
    const tl = gsap.timeline();
    
    // Animate main title letters
    tl.fromTo('.letter', 
      {
        y: 200,
        opacity: 0,
        rotation: -45,
        scale: 0.5
      },
      {
        y: 0,
        opacity: 1,
        rotation: 0,
        scale: 1,
        duration: 1.2,
        ease: "power4.out",
        stagger: {
          each: 0.05,
          from: "random"
        }
      }
    );

    // Animate overlapping layers
    tl.fromTo('.type-layer',
      {
        opacity: 0,
        scale: 1.5,
        rotation: 15
      },
      {
        opacity: 1,
        scale: 1,
        rotation: 0,
        duration: 1,
        ease: "power3.inOut",
        stagger: 0.2
      },
      "-=0.8"
    );

    // Animate lines
    tl.fromTo('.geo-line',
      {
        scaleX: 0
      },
      {
        scaleX: 1,
        duration: 0.8,
        ease: "power2.inOut",
        stagger: 0.1
      },
      "-=0.5"
    );

    // Scroll animations without ScrollTrigger
    const observerOptions = {
      threshold: 0.3,
      rootMargin: '0px'
    };

    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          gsap.fromTo(entry.target,
            {
              y: 100,
              opacity: 0,
              skewY: 10
            },
            {
              y: 0,
              opacity: 1,
              skewY: 0,
              duration: 1,
              ease: "power3.out"
            }
          );
          observer.unobserve(entry.target);
        }
      });
    }, observerOptions);

    // Observe scroll elements
    document.querySelectorAll('.scroll-text').forEach(el => {
      observer.observe(el);
    });

    // Parallax on scroll
    const handleScroll = () => {
      const scrolled = window.scrollY;
      const parallaxSlow = document.querySelectorAll('.parallax-slow');
      const parallaxFast = document.querySelectorAll('.parallax-fast');
      
      parallaxSlow.forEach(el => {
        gsap.to(el, {
          y: scrolled * 0.5,
          duration: 0
        });
      });
      
      parallaxFast.forEach(el => {
        gsap.to(el, {
          y: scrolled * 0.8,
          duration: 0
        });
      });
    };
    window.addEventListener('scroll', handleScroll);

    return () => {
      window.removeEventListener('mousemove', moveCursor);
      window.removeEventListener('scroll', handleScroll);
      observer.disconnect();
    };
  }, []);

  // Split text into letters
  const splitText = (text: string) => {
    return text.split('').map((letter, index) => (
      <span key={index} className="letter inline-block">
        {letter === ' ' ? '\u00A0' : letter}
      </span>
    ));
  };

  return (
    <div ref={containerRef} className="relative min-h-[200vh]">
      {/* Custom Cursor */}
      <div 
        ref={cursorRef}
        className="fixed w-5 h-5 border border-white rounded-full pointer-events-none z-50 mix-blend-difference"
      />

      {/* Noise Overlay */}
      <div className="noise" />

      {/* Hero Section */}
      <section className="hero relative h-screen overflow-hidden">
        {/* Background Layers */}
        <div className="fixed-layer">
          {/* Geometric Grid */}
          <div className="absolute inset-0">
            {[...Array(20)].map((_, i) => (
              <div
                key={`v-${i}`}
                className="geo-line geo-line-v opacity-10"
                style={{ left: `${i * 5}%` }}
              />
            ))}
            {[...Array(20)].map((_, i) => (
              <div
                key={`h-${i}`}
                className="geo-line geo-line-h opacity-10"
                style={{ top: `${i * 5}%` }}
              />
            ))}
          </div>
        </div>

        {/* Main Typography */}
        <div className="relative h-full flex items-center justify-center">
          <div className="relative">
            {/* Base Layer */}
            <h1 className="type-anton text-[var(--type-massive)] leading-[0.8] tracking-[var(--letter-compressed)]">
              {splitText('reCONTACT')}
            </h1>
            
            {/* Overlapping Layers */}
            <div className="absolute top-0 left-0 type-layer">
              <h1 className="type-bebas text-[var(--type-massive)] leading-[0.8] text-outline opacity-50 transform translate-x-4 -translate-y-4">
                reCONTACT
              </h1>
            </div>
            
            <div className="absolute top-0 left-0 type-layer">
              <h1 className="type-oswald text-[var(--type-massive)] leading-[0.8] opacity-30 transform -translate-x-8 translate-y-8 mix-blend-multiply">
                reCONTACT
              </h1>
            </div>

            <div className="absolute top-0 left-0 type-layer parallax-slow">
              <h1 className="type-russo text-[var(--type-massive)] leading-[0.8] text-outline-thick opacity-20 transform translate-x-12 translate-y-12">
                reCONTACT
              </h1>
            </div>

            {/* ICAL Layer */}
            <div className="absolute -bottom-8 right-0 type-layer">
              <span className="type-teko text-[var(--type-huge)] text-[var(--electric-blue)] opacity-80">
                ICAL
              </span>
            </div>

            {/* Glitch Layer */}
            <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 type-layer">
              <span className="type-archivo text-[var(--type-xl)] text-glitch" data-text="OSINT">
                OSINT
              </span>
            </div>
          </div>
        </div>

        {/* Floating Elements */}
        <div className="absolute top-20 left-10 parallax-fast">
          <div className="type-barlow text-[var(--type-sm)] uppercase tracking-[var(--letter-ultra-expanded)] opacity-50">
            Advanced Discovery Platform
          </div>
        </div>

        <div className="absolute bottom-20 right-10 parallax-slow">
          <div className="type-shoulders text-[var(--type-md)] text-outline">
            by ae.ltd
          </div>
        </div>

        {/* Corner Marks */}
        <div className="absolute top-10 left-10">
          <div className="geo-line geo-line-h w-20" />
          <div className="geo-line geo-line-v h-20" />
        </div>
        <div className="absolute top-10 right-10">
          <div className="geo-line geo-line-h w-20 ml-auto" />
          <div className="geo-line geo-line-v h-20 ml-auto" />
        </div>
        <div className="absolute bottom-10 left-10">
          <div className="geo-line geo-line-h w-20" />
          <div className="geo-line geo-line-v h-20 -mt-20" />
        </div>
        <div className="absolute bottom-10 right-10">
          <div className="geo-line geo-line-h w-20 ml-auto" />
          <div className="geo-line geo-line-v h-20 ml-auto -mt-20" />
        </div>
      </section>

      {/* Content Sections */}
      <section className="relative py-32 px-10">
        <div className="max-w-7xl mx-auto">
          {/* Section Title */}
          <div className="mb-20 scroll-text">
            <h2 className="type-bebas text-[var(--type-xxl)] mb-4">
              <span className="text-outline">INTEL</span>
              <span className="ml-4">LIGENCE</span>
            </h2>
            <div className="geo-line geo-line-h w-1/3 opacity-50" />
          </div>

          {/* Grid Layout */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-20">
            {/* Card 1 */}
            <div className="scroll-text relative">
              <div className="mb-8">
                <span className="type-anton text-[var(--type-giant)] text-[var(--electric-blue)] opacity-20">
                  01
                </span>
              </div>
              <h3 className="type-oswald text-[var(--type-lg)] mb-4">
                SEARCH
              </h3>
              <p className="type-barlow text-[var(--type-base)] font-light leading-relaxed opacity-70">
                Multi-source aggregation algorithms parse through digital footprints with surgical precision.
              </p>
              <div className="absolute -top-4 -left-4 w-32 h-32 geo-circle opacity-10" />
            </div>

            {/* Card 2 */}
            <div className="scroll-text relative">
              <div className="mb-8">
                <span className="type-anton text-[var(--type-giant)] text-[var(--neon-green)] opacity-20">
                  02
                </span>
              </div>
              <h3 className="type-oswald text-[var(--type-lg)] mb-4">
                ANALYZE
              </h3>
              <p className="type-barlow text-[var(--type-base)] font-light leading-relaxed opacity-70">
                Pattern recognition engines decode social networks and professional connections.
              </p>
              <div className="absolute -top-4 -right-4 w-32 h-32 geo-circle opacity-10" />
            </div>

            {/* Card 3 */}
            <div className="scroll-text relative">
              <div className="mb-8">
                <span className="type-anton text-[var(--type-giant)] text-[var(--plasma-red)] opacity-20">
                  03
                </span>
              </div>
              <h3 className="type-oswald text-[var(--type-lg)] mb-4">
                VERIFY
              </h3>
              <p className="type-barlow text-[var(--type-base)] font-light leading-relaxed opacity-70">
                Confidence scoring algorithms validate discovered intelligence with mathematical certainty.
              </p>
              <div className="absolute -bottom-4 -left-4 w-32 h-32 geo-circle opacity-10" />
            </div>
          </div>
        </div>
      </section>

      {/* Large Typography Section */}
      <section className="relative py-32 overflow-hidden">
        <div className="relative">
          <div className="type-shoulders text-[var(--type-huge)] text-center leading-[0.8] scroll-text">
            <div className="text-outline">CONTACT</div>
            <div className="mt-4">DISCOVERY</div>
            <div className="mt-4 text-outline-thick">REIMAGINED</div>
          </div>
          
          {/* Background Text */}
          <div className="absolute top-0 left-0 w-full h-full flex items-center justify-center opacity-5 pointer-events-none">
            <div className="type-anton text-[calc(var(--type-massive)*2)] leading-none">
              AE
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="relative py-32 px-10">
        <div className="max-w-4xl mx-auto text-center">
          <div className="scroll-text">
            <h2 className="type-russo text-[var(--type-xl)] mb-12 text-shadow-brutal">
              INITIALIZE SEQUENCE
            </h2>
            <div className="flex gap-8 justify-center">
              <button className="group relative px-12 py-6 overflow-hidden">
                <span className="relative z-10 type-teko text-[var(--type-md)] tracking-[var(--letter-expanded)]">
                  ENGAGE
                </span>
                <div className="absolute inset-0 border border-white transition-all duration-300 group-hover:bg-white" />
                <div className="absolute inset-0 bg-white scale-x-0 origin-left transition-transform duration-300 group-hover:scale-x-100" />
                <span className="absolute inset-0 flex items-center justify-center type-teko text-[var(--type-md)] tracking-[var(--letter-expanded)] text-black opacity-0 transition-opacity duration-300 group-hover:opacity-100">
                  ENGAGE
                </span>
              </button>
              
              <button className="group relative px-12 py-6 overflow-hidden">
                <span className="relative z-10 type-teko text-[var(--type-md)] tracking-[var(--letter-expanded)] text-outline">
                  EXPLORE
                </span>
                <div className="absolute inset-0 border border-white" />
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="relative py-20 px-10 border-t border-white border-opacity-20">
        <div className="max-w-7xl mx-auto flex justify-between items-end">
          <div>
            <div className="type-archivo text-[var(--type-lg)] mb-2">reCONTACTICAL</div>
            <div className="type-barlow text-[var(--type-sm)] opacity-50">© 2024 ae.ltd</div>
          </div>
          <div className="text-right">
            <div className="type-barlow text-[var(--type-sm)] uppercase tracking-[var(--letter-expanded)] opacity-50">
              <div>SYSTEM: ONLINE</div>
              <div>VERSION: 1.0.0</div>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}