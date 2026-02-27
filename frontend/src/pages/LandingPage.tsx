import { motion } from "framer-motion";
import {
  Cpu,
  Target,
  Sparkles,
  ArrowRight,
  TrendingUp,
  BrainCircuit,
} from "lucide-react";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";

const LandingPage: React.FC = () => {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.2,
        delayChildren: 0.3,
      },
    },
  };

  const itemVariants = {
    hidden: { y: 20, opacity: 0 },
    visible: {
      y: 0,
      opacity: 1,
      transition: { duration: 0.5, ease: [0.22, 1, 0.36, 1] },
    },
  };

  const features = [
    {
      icon: <BrainCircuit className="w-6 h-6 text-indigo-400" />,
      title: "AI Skill Analysis",
      description:
        "Deep-learning models analyze your resume to extract hidden skills and quantify your expertise.",
    },
    {
      icon: <Target className="w-6 h-6 text-purple-400" />,
      title: "Semantic Job Matching",
      description:
        "Match with jobs based on true meaning, not just keywords, with our 60% semantic similarity engine.",
    },
    {
      icon: <Sparkles className="w-6 h-6 text-pink-400" />,
      title: "Resume Optimization",
      description:
        "Get real-time, AI-powered suggestions to tailor your resume for specifically targeted job roles.",
    },
    {
      icon: <TrendingUp className="w-6 h-6 text-emerald-400" />,
      title: "Career Prediction",
      description:
        "Visualize your career trajectory and identify the missing skills needed for your dream role.",
    },
  ];

  return (
    <div className="min-h-screen relative overflow-hidden bg-background">
      {/* Background Decorative Elements */}
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-primary/20 rounded-full blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-primary-vibrant/20 rounded-full blur-[120px] pointer-events-none" />

      {/* Navigation */}
      <nav className="fixed top-0 w-full z-50 glass">
        <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-10 h-10 rounded-xl bg-premium-gradient flex items-center justify-center">
              <Cpu className="w-6 h-6 text-white" />
            </div>
            <span className="text-xl font-bold tracking-tight">SkillGaps</span>
          </div>

          <div className="hidden md:flex items-center gap-8 text-sm font-medium text-white/70">
            <a href="#features" className="hover:text-white transition-colors">
              Features
            </a>
            <a href="#" className="hover:text-white transition-colors">
              About
            </a>
            <a href="#" className="hover:text-white transition-colors">
              Pricing
            </a>
          </div>

          <div className="flex items-center gap-4">
            <Button variant="ghost" size="sm">
              Login
            </Button>
            <Button size="sm">Get Started</Button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-40 pb-20 px-6">
        <div className="max-w-7xl mx-auto text-center">
          <motion.div
            variants={containerVariants}
            initial="hidden"
            animate="visible"
          >
            <motion.div
              variants={itemVariants}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass border-primary/20 mb-8"
            >
              <Sparkles className="w-4 h-4 text-primary" />
              <span className="text-xs font-semibold uppercase tracking-wider text-primary">
                Powered by Gemini AI
              </span>
            </motion.div>

            <motion.h1
              variants={itemVariants}
              className="text-5xl md:text-7xl font-bold mb-6 leading-tight"
            >
              Bridge the Gap to Your <br />
              <span className="text-gradient">Dream Career</span>
            </motion.h1>

            <motion.p
              variants={itemVariants}
              className="max-w-2xl mx-auto text-lg text-white/60 mb-10 leading-relaxed"
            >
              Experience the next generation of career intelligence. Analyze
              your skills, find perfect matches, and optimize your path with
              state-of-the-art AI.
            </motion.p>

            <motion.div
              variants={itemVariants}
              className="flex flex-col sm:flex-row items-center justify-center gap-4"
            >
              <Button size="lg" className="group">
                Start Free Analysis
                <ArrowRight className="ml-2 w-5 h-5 group-hover:translate-x-1 transition-transform" />
              </Button>
              <Button size="lg" variant="secondary">
                View Demo
              </Button>
            </motion.div>

            {/* Dashboard Preview Mockup */}
            <motion.div
              variants={itemVariants}
              className="mt-20 relative p-4 rounded-3xl glass backdrop-blur-2xl border-white/10"
            >
              <div className="aspect-[16/9] bg-[#0c0c0e] rounded-2xl border border-border overflow-hidden relative shadow-2xl">
                <div className="absolute inset-0 bg-premium-gradient opacity-5" />
                <div className="absolute top-0 left-0 w-full h-12 border-b border-border flex items-center px-4 gap-2">
                  <div className="w-3 h-3 rounded-full bg-red-500/20" />
                  <div className="w-3 h-3 rounded-full bg-yellow-500/20" />
                  <div className="w-3 h-3 rounded-full bg-green-500/20" />
                </div>
                <div className="flex h-full pt-12">
                  <div className="w-48 border-r border-border p-4 flex flex-col gap-4">
                    <div className="h-4 w-full bg-white/5 rounded" />
                    <div className="h-4 w-2/3 bg-white/5 rounded" />
                    <div className="h-4 w-full bg-white/5 rounded" />
                  </div>
                  <div className="flex-1 p-8 grid grid-cols-3 gap-6">
                    <Card className="h-32 border-dashed border-white/5 bg-transparent" />
                    <Card className="h-32 border-dashed border-white/5 bg-transparent" />
                    <Card className="h-32 border-dashed border-white/5 bg-transparent" />
                    <div className="col-span-3 h-48 rounded-2xl bg-white/5" />
                  </div>
                </div>
              </div>
            </motion.div>
          </motion.div>
        </div>
      </section>

      {/* Features Grid */}
      <section id="features" className="py-20 px-6 bg-[#08080a]">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">
              Powerful Features
            </h2>
            <p className="text-white/60">
              Everything you need to navigate the modern job market.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, idx) => (
              <motion.div
                key={idx}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: idx * 0.1 }}
              >
                <Card className="h-full flex flex-col items-start gap-4 hover:translate-y-[-8px]">
                  <div className="w-12 h-12 rounded-xl bg-white/5 flex items-center justify-center">
                    {feature.icon}
                  </div>
                  <h3 className="text-xl font-bold">{feature.title}</h3>
                  <p className="text-sm text-white/50 leading-relaxed">
                    {feature.description}
                  </p>
                </Card>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-6">
        <div className="max-w-5xl mx-auto rounded-3xl bg-premium-gradient p-12 text-center relative overflow-hidden">
          <div className="absolute inset-0 bg-black/20" />
          <div className="relative z-10">
            <h2 className="text-3xl md:text-5xl font-bold mb-6 text-white">
              Ready to bridge your gap?
            </h2>
            <p className="text-lg text-white/80 mb-10 max-w-2xl mx-auto font-medium">
              Join thousands of professionals using AI to accelerate their
              careers.
            </p>
            <Button
              variant="secondary"
              size="lg"
              className="bg-white text-primary border-none hover:bg-white/90"
            >
              Create Free Account
            </Button>
          </div>
        </div>
      </section>

      <footer className="py-10 border-t border-border text-center text-white/40 text-sm">
        <p>&copy; 2024 SkillGaps AI. All rights reserved.</p>
      </footer>
    </div>
  );
};

export default LandingPage;
