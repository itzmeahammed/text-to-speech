import React, { useEffect } from 'react';
import { motion } from 'framer-motion';
import Hero from './components/Hero';
import BlogInput from './components/BlogInput';
import VoiceSelector from './components/VoiceSelector';
import GenerateSection from './components/GenerateSection';
import Testimonials from './components/Testimonials';
import FAQ from './components/FAQ';
import Footer from './components/Footer';
import { AppProvider, useAppContext } from './context/AppContext';

// Main app content component
const AppContent = () => {
  const { loadVoices } = useAppContext();
  
  // Load voices when component mounts
  useEffect(() => {
    loadVoices();
  }, [loadVoices]);
  
  return (
    <div className="min-h-screen bg-slate-900 text-white overflow-x-hidden">
      {/* Scroll-triggered animations container */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.6 }}
      >
        <Hero />
        <BlogInput />
        <VoiceSelector />
        <GenerateSection />
        <Testimonials />
        <FAQ />
        <Footer />
      </motion.div>

      {/* Background Music Toggle - Hidden for demo */}
      <div className="fixed top-4 right-4 z-50 opacity-0 pointer-events-none">
        <motion.button
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ delay: 3 }}
          className="p-3 bg-white/5 backdrop-blur-xl border border-white/10 rounded-full text-white hover:bg-white/10 transition-all duration-300"
        >
          🎵
        </motion.button>
      </div>
    </div>
  );
};

// Main App component with context provider
function App() {
  return (
    <AppProvider>
      <AppContent />
    </AppProvider>
  );
}

export default App;