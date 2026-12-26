import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
export default function App() {
  useEffect(() => {
    gsap.to('.box', { width: 400, left: 100, duration: 1, scrollTrigger: { trigger: '.box' } });
    window.addEventListener('scroll', () => { document.body.style.top = '0px'; });
    setInterval(() => { el.style.transform = 'x'; }, 16);
    requestAnimationFrame(loop);
  }, []);
  return <motion.div animate={{ width: 200 }} />;
}
