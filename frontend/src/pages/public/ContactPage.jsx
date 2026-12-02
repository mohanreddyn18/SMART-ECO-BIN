import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { FiArrowLeft, FiMail, FiMapPin, FiShield } from 'react-icons/fi';

export default function ContactPage() {
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (event) => {
    event.preventDefault();
    setSubmitted(true);
  };

  return (
    <main className="eco-auth-page">
      <section className="eco-auth-shell" style={{ maxWidth: '760px' }}>
        <Link to="/" className="eco-auth-back"><FiArrowLeft /> Back to EcoSort</Link>
        <div className="eco-auth-card">
          <span className="eco-section-label"><i>06</i> CONTACT</span>
          <h1>Project & support information</h1>
          <p>Use this form to prepare a support request. Email delivery is configured by the project maintainer before public deployment.</p>

          {submitted ? (
            <div className="alert alert-success" role="status">
              Your support request is ready. A project maintainer can follow up after email delivery is configured.
            </div>
          ) : (
            <form onSubmit={handleSubmit}>
              <div className="eco-auth-field">
                <label htmlFor="contact-name">Name</label>
                <input id="contact-name" name="name" className="eco-auth-input" autoComplete="name" required />
              </div>
              <div className="eco-auth-field">
                <label htmlFor="contact-email">Email</label>
                <input id="contact-email" name="email" type="email" className="eco-auth-input" autoComplete="email" required />
              </div>
              <div className="eco-auth-field">
                <label htmlFor="contact-message">Message</label>
                <textarea id="contact-message" name="message" className="eco-auth-input" rows="5" required />
              </div>
              <button type="submit" className="eco-auth-submit"><FiMail /> Prepare request</button>
            </form>
          )}

          <div className="eco-auth-meta" style={{ marginTop: '1.5rem' }}>
            <span><FiMapPin /> Project team</span>
            <span><FiShield /> Privacy-first waste platform</span>
          </div>
        </div>
      </section>
    </main>
  );
}
