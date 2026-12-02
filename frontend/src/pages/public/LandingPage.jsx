import { Link } from 'react-router-dom';
import {
  FiArrowDown,
  FiArrowRight,
  FiCamera,
  FiCheckCircle,
  FiLayers,
  FiRefreshCw,
  FiShield,
  FiTarget,
  FiTrendingUp
} from 'react-icons/fi';

const imageBase = '/images/';

export default function LandingPage() {
  const dashboardPath = '/dashboard';

  return (
    <div className="eco-site">
      <header className="eco-site-header">
        <div className="eco-site-nav">
          <a className="eco-wordmark" href="#home" aria-label="EcoSort AI home">
            <span className="eco-wordmark-icon"><FiRefreshCw /></span>
            <span>EcoSort <b>AI</b><small>SMART WASTE. BETTER TOMORROW.</small></span>
          </a>
          <nav className="eco-site-links" aria-label="Main navigation">
            <a href="#about">About</a>
            <a href="#how-it-works">How it works</a>
            <a href="#ai-classification">AI classification</a>
            <a href="#sanitation">Sanitation</a>
          </nav>
          <div className="eco-site-actions">
            <Link to="/detect" className="eco-action-button eco-action-primary">Start identifying <FiArrowRight /></Link>
          </div>
        </div>
      </header>

      <main>
        <section className="eco-hero" id="home">
          <div className="eco-hero-layout">
            <div className="eco-hero-copy">
              <span className="eco-kicker"><i /> A clearer way to sort</span>
              <h1>Make waste<br />make <em>sense.</em></h1>
              <p>Everyday sorting, made a little easier. EcoSort AI helps you identify waste, choose the right stream, and see the bigger picture.</p>
              <div className="eco-hero-actions">
                <Link to="/detect" className="eco-action-button eco-action-primary eco-action-large">
                  Start identifying <FiArrowRight />
                </Link>
                <Link to="/dashboard" className="eco-secondary-link">Explore dashboard</Link>
              </div>
              <div className="eco-hero-reassurance"><FiCheckCircle /> Practical guidance, powered by AI</div>
            </div>
            <figure className="eco-hero-photo">
              <img src={`${imageBase}sorting-hero.jpg`} alt="Color-coded household waste sorting bins" fetchPriority="high" />
              <figcaption className="eco-photo-caption">
                <span className="eco-photo-icon"><FiLayers /></span>
                <span><small>BETTER SORTING STARTS HERE</small><strong>One clear choice at a time</strong></span>
                <span className="eco-caption-arrow"><FiArrowRight /></span>
              </figcaption>
              <span className="eco-photo-index">SORT WITH PURPOSE <i /> ECO AI</span>
            </figure>
          </div>
          <a className="eco-scroll-hint" href="#about"><span>SCROLL TO EXPLORE</span><FiArrowDown /></a>
        </section>

        <section className="eco-about eco-content-section" id="about">
          <div className="eco-about-intro">
            <span className="eco-section-label"><i>01</i> THE ECO SORT APPROACH</span>
            <h2>Small decisions.<br /><em>Lasting difference.</em></h2>
          </div>
          <div className="eco-about-copy">
            <p>Waste shouldn’t be a guessing game. EcoSort AI brings image classification and thoughtful guidance together, so people and teams can make informed choices with everyday materials.</p>
            <p>From a single bottle to a busy waste stream, it’s a practical companion for cleaner sorting and more visible sanitation activity.</p>
            <Link to="/dashboard" className="eco-inline-link">Explore EcoSort <FiArrowRight /></Link>
          </div>
          <div className="eco-proof-points">
            <div><FiCamera /><strong>Image-led</strong><span>Understand everyday materials</span></div>
            <div><FiLayers /><strong>Made for mixed waste</strong><span>Review multiple items together</span></div>
            <div><FiShield /><strong>Insightful</strong><span>Analytics grounded in real records</span></div>
          </div>
        </section>

        <section className="eco-how-section" id="how-it-works">
          <div className="eco-content-section eco-how-inner">
            <div className="eco-section-heading">
              <div><span className="eco-section-label"><i>02</i> SIMPLE BY DESIGN</span><h2>See it. Sort it.<br /><em>Feel sure.</em></h2></div>
              <p>A few clear steps turn a photo into a practical next action.</p>
            </div>
            <div className="eco-steps">
              <article><span className="eco-step-count">01</span><FiCamera /><h3>Capture</h3><p>Upload an image of an item or a mixed group of waste.</p></article>
              <article><span className="eco-step-count">02</span><FiTarget /><h3>Understand</h3><p>AI identifies materials and highlights detected objects.</p></article>
              <article><span className="eco-step-count">03</span><FiCheckCircle /><h3>Take action</h3><p>Follow clear recommendations for the right waste stream.</p></article>
            </div>
          </div>
        </section>

        <section className="eco-feature-section eco-content-section" id="ai-classification">
          <div className="eco-feature-photo">
            <img src={`${imageBase}phone-identification.jpg`} alt="A person using a smartphone to look something up" loading="lazy" />
            <div className="eco-scan-overlay"><span><FiTarget /></span><div><small>AI-ASSISTED SORTING</small><strong>Recognize everyday waste</strong></div></div>
            <span className="eco-image-credit">PHOTO: UNSPLASH</span>
          </div>
          <div className="eco-feature-copy">
            <span className="eco-section-label"><i>03</i> AI WASTE CLASSIFICATION</span>
            <h2>A little more<br /><em>clarity, at a glance.</em></h2>
            <p>Use your photo to explore likely waste materials. EcoSort AI pairs its existing image classifier and multi-item detector with clear disposal guidance.</p>
            <ul><li><FiCheckCircle /> Common recyclable, organic, and residual materials</li><li><FiCheckCircle /> Visual guidance for mixed-item detection</li><li><FiCheckCircle /> Confidence details and preparation tips</li></ul>
            <Link to="/detect" className="eco-action-button eco-action-primary">Try AI classification <FiArrowRight /></Link>
          </div>
        </section>

        <section className="eco-stream-strip" aria-label="Waste streams">
          <div className="eco-content-section eco-stream-inner">
            <div><span className="eco-section-label"><i>04</i> SORTING, MADE CLEAR</span><h2>Different materials.<br /><em>Better destinations.</em></h2></div>
            <div className="eco-streams">
              <div><span className="eco-stream-dot organic" /><strong>Organic</strong><small>Food scraps & compostables</small></div>
              <div><span className="eco-stream-dot recyclable" /><strong>Recyclable</strong><small>Paper, glass, metal & plastic</small></div>
              <div><span className="eco-stream-dot special" /><strong>Special handling</strong><small>Batteries & hazardous items</small></div>
            </div>
          </div>
        </section>

        <section className="eco-feature-section eco-feature-reverse eco-content-section" id="sanitation">
          <div className="eco-feature-photo">
            <img src={`${imageBase}recycling-facility.jpg`} alt="Separate compost, waste, and recycling bins in a clean outdoor setting" loading="lazy" />
            <div className="eco-scan-overlay"><span><FiTrendingUp /></span><div><small>SANITATION MONITORING</small><strong>Patterns worth noticing</strong></div></div>
            <span className="eco-image-credit">PHOTO: UNSPLASH</span>
          </div>
          <div className="eco-feature-copy">
            <span className="eco-section-label"><i>05</i> SMART SANITATION MONITORING</span>
            <h2>Find the signal<br /><em>in everyday activity.</em></h2>
            <p>Existing analytics and sanitation intelligence help teams explore waste patterns and operational signals using the records available to their account.</p>
            <ul><li><FiCheckCircle /> Activity and waste-stream trends</li><li><FiCheckCircle /> Data-driven sanitation indicators</li><li><FiCheckCircle /> Dedicated administrator insights</li></ul>
            <Link to="/sanitation" className="eco-inline-link">
              View public insights <FiArrowRight />
            </Link>
          </div>
        </section>

        <section className="eco-final-cta" id="get-started">
          <img src={`${imageBase}sustainability.jpg`} alt="" loading="lazy" />
          <div className="eco-final-cta-shade" />
          <div className="eco-final-cta-content">
            <span className="eco-kicker"><i /> START WITH ONE BETTER CHOICE</span>
            <h2>Ready to make<br />sorting <em>simpler?</em></h2>
            <p>Join EcoSort AI and bring a little more confidence to everyday waste decisions.</p>
            <div className="eco-hero-actions">
              <Link to="/detect" className="eco-action-button eco-action-light">
                Start identifying <FiArrowRight />
              </Link>
              <Link to="/dashboard" className="eco-secondary-link eco-secondary-light">Explore the dashboard</Link>
            </div>
          </div>
          <span className="eco-cta-note"><FiRefreshCw /> A cleaner future, one thoughtful step at a time</span>
        </section>
      </main>

      <footer className="eco-site-footer">
        <a className="eco-wordmark" href="#home"><span className="eco-wordmark-icon"><FiRefreshCw /></span><span>EcoSort <b>AI</b><small>SMART WASTE. BETTER TOMORROW.</small></span></a>
        <p>AI-assisted waste sorting and sanitation insights.</p>
        <span>© {new Date().getFullYear()} EcoSort AI</span>
        <a className="eco-photo-source-link" href="https://unsplash.com/license" target="_blank" rel="noreferrer">Photography: Unsplash</a>
      </footer>
    </div>
  );
}
