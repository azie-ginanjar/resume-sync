import { useState } from 'react';
import { Download, ArrowLeft } from 'lucide-react';
import { useAppStore } from '../store/useAppStore';
import { ApiClient } from '../api/client';
import './ReviewEditor.css';

export function ReviewEditor() {
  const { documentPayload, setDocumentPayload, setCurrentView } = useAppStore();
  const [isDownloading, setIsDownloading] = useState(false);

  if (!documentPayload) return null;

  const handleDownload = async (type: 'cv' | 'cover_letter') => {
    setIsDownloading(true);
    try {
      await ApiClient.downloadPdf(documentPayload, type);
    } catch (error) {
      alert('Failed to download PDF');
    } finally {
      setIsDownloading(false);
    }
  };

  const updateSummary = (val: string) => setDocumentPayload({ ...documentPayload, professional_summary: val });
  
  const updateSkill = (val: string) => setDocumentPayload({ 
    ...documentPayload, 
    skills: val.split(',').map(s => s.trim()) 
  });

  return (
    <div className="review-editor">
      <div className="review-header">
        <button className="btn btn-outline" onClick={() => setCurrentView('UPLOAD')}>
          <ArrowLeft size={16} /> Start Over
        </button>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <button className="btn btn-primary" onClick={() => handleDownload('cover_letter')} disabled={isDownloading}>
            <Download size={16} /> Cover Letter PDF
          </button>
          <button className="btn btn-primary" onClick={() => handleDownload('cv')} disabled={isDownloading}>
            <Download size={16} /> ATS Resume PDF
          </button>
        </div>
      </div>

      <div className="review-split">
        {/* Left: Editor */}
        <div className="editor-panel glass-panel" style={{ overflowY: 'auto', maxHeight: 'calc(100vh - 120px)' }}>
          <h2>Edit Final Output</h2>
          
          <div className="editor-section">
            <h3>Professional Summary</h3>
            <textarea 
              className="textarea-field" 
              rows={4} 
              value={documentPayload.professional_summary}
              onChange={(e) => updateSummary(e.target.value)}
            />
          </div>

          <div className="editor-section">
            <h3>Work Experience</h3>
            {documentPayload.work_experience.map((exp, i) => (
              <div key={i} style={{ marginBottom: '1rem', padding: '1rem', background: 'rgba(0,0,0,0.2)', borderRadius: '8px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                  <strong>{exp.company}</strong>
                  <span>{exp.duration}</span>
                </div>
                <div style={{ fontStyle: 'italic', marginBottom: '0.5rem' }}>{exp.role}</div>
                {exp.bullets.map((b, bIdx) => (
                  <textarea
                    key={bIdx}
                    className="textarea-field"
                    style={{ marginBottom: '0.5rem', fontSize: '0.85rem' }}
                    rows={2}
                    value={b.tailored}
                    onChange={(e) => {
                      const newPayload = { ...documentPayload };
                      newPayload.work_experience[i].bullets[bIdx].tailored = e.target.value;
                      setDocumentPayload(newPayload);
                    }}
                  />
                ))}
              </div>
            ))}
          </div>

          <div className="editor-section">
            <h3>Education</h3>
            {documentPayload.education?.map((edu, i) => (
              <div key={i} style={{ marginBottom: '1rem', padding: '1rem', background: 'rgba(0,0,0,0.2)', borderRadius: '8px' }}>
                <input className="input-field" value={edu.degree} onChange={(e) => {
                  const newPayload = { ...documentPayload };
                  newPayload.education[i].degree = e.target.value;
                  setDocumentPayload(newPayload);
                }} placeholder="Degree" style={{marginBottom:'0.5rem'}} />
                <input className="input-field" value={edu.university} onChange={(e) => {
                  const newPayload = { ...documentPayload };
                  newPayload.education[i].university = e.target.value;
                  setDocumentPayload(newPayload);
                }} placeholder="University" style={{marginBottom:'0.5rem'}} />
                <input className="input-field" value={edu.year} onChange={(e) => {
                  const newPayload = { ...documentPayload };
                  newPayload.education[i].year = e.target.value;
                  setDocumentPayload(newPayload);
                }} placeholder="Year" />
              </div>
            ))}
          </div>

          <div className="editor-section">
            <h3>Projects</h3>
            {documentPayload.projects?.map((proj, i) => (
              <div key={i} style={{ marginBottom: '1rem', padding: '1rem', background: 'rgba(0,0,0,0.2)', borderRadius: '8px' }}>
                <input className="input-field" value={proj.name} onChange={(e) => {
                  const newPayload = { ...documentPayload };
                  newPayload.projects[i].name = e.target.value;
                  setDocumentPayload(newPayload);
                }} placeholder="Project Name" style={{marginBottom:'0.5rem'}} />
                <textarea className="textarea-field" value={proj.description} onChange={(e) => {
                  const newPayload = { ...documentPayload };
                  newPayload.projects[i].description = e.target.value;
                  setDocumentPayload(newPayload);
                }} placeholder="Description" rows={2} />
              </div>
            ))}
          </div>
          
          <div className="editor-section">
            <h3>Certifications</h3>
            {documentPayload.certifications?.map((cert, i) => (
              <div key={i} style={{ marginBottom: '1rem', padding: '1rem', background: 'rgba(0,0,0,0.2)', borderRadius: '8px' }}>
                <input className="input-field" value={cert.name} onChange={(e) => {
                  const newPayload = { ...documentPayload };
                  newPayload.certifications[i].name = e.target.value;
                  setDocumentPayload(newPayload);
                }} placeholder="Certification Name" style={{marginBottom:'0.5rem'}} />
                <input className="input-field" value={cert.year} onChange={(e) => {
                  const newPayload = { ...documentPayload };
                  newPayload.certifications[i].year = e.target.value;
                  setDocumentPayload(newPayload);
                }} placeholder="Year" />
              </div>
            ))}
          </div>

          <div className="editor-section">
            <h3>Awards</h3>
            {documentPayload.awards?.map((award, i) => (
              <div key={i} style={{ marginBottom: '1rem', padding: '1rem', background: 'rgba(0,0,0,0.2)', borderRadius: '8px' }}>
                <input className="input-field" value={award.name} onChange={(e) => {
                  const newPayload = { ...documentPayload };
                  newPayload.awards[i].name = e.target.value;
                  setDocumentPayload(newPayload);
                }} placeholder="Award Name" style={{marginBottom:'0.5rem'}} />
                <input className="input-field" value={award.year} onChange={(e) => {
                  const newPayload = { ...documentPayload };
                  newPayload.awards[i].year = e.target.value;
                  setDocumentPayload(newPayload);
                }} placeholder="Year" />
              </div>
            ))}
          </div>

          <div className="editor-section">
            <h3>Skills (Comma separated)</h3>
            <textarea 
              className="textarea-field" 
              rows={2} 
              value={documentPayload.skills.join(', ')}
              onChange={(e) => updateSkill(e.target.value)}
            />
          </div>

        </div>

        {/* Right: HTML Preview */}
        <div className="preview-panel" style={{ fontFamily: 'Arial, Helvetica, sans-serif', color: '#000', backgroundColor: '#fff', fontSize: '10pt', lineHeight: 1.35, overflowY: 'auto' }}>
          
          <div style={{ display: 'table', width: '100%', marginBottom: '25px' }}>
            <div style={{ display: 'table-cell', verticalAlign: 'middle', width: '33.33%', textAlign: 'left', fontSize: '9pt', lineHeight: 1.4 }}>
              {documentPayload.contact_info.location && <div>{documentPayload.contact_info.location}</div>}
              {documentPayload.contact_info.email && <div>{documentPayload.contact_info.email}</div>}
              {documentPayload.contact_info.phone && <div>{documentPayload.contact_info.phone}</div>}
            </div>
            <div style={{ display: 'table-cell', verticalAlign: 'middle', width: '33.33%', textAlign: 'center' }}>
              <h1 style={{ fontSize: '20pt', margin: 0, fontWeight: 'normal', color: '#000' }}>{documentPayload.candidate_name}</h1>
            </div>
            <div style={{ display: 'table-cell', verticalAlign: 'middle', width: '33.33%', textAlign: 'right', fontSize: '9pt', lineHeight: 1.4 }}>
              {documentPayload.contact_info.linkedin && <div>{documentPayload.contact_info.linkedin}</div>}
              {documentPayload.contact_info.github && <div>{documentPayload.contact_info.github}</div>}
            </div>
          </div>

          <h2 className="pragmatic-h2">Professional Summary</h2>
          <div style={{ marginBottom: '15px', textAlign: 'justify' }}>
            {documentPayload.professional_summary}
          </div>

          <h2 className="pragmatic-h2">Work Experience</h2>
          <div style={{ marginBottom: '15px', textAlign: 'justify' }}>
            {documentPayload.work_experience.map((exp, i) => (
              <div key={i} style={{ marginBottom: '10px' }}>
                <div style={{ display: 'table', width: '100%', fontWeight: 'bold' }}>
                  <div style={{ display: 'table-cell', textAlign: 'left', width: '35%' }}>{exp.role}</div>
                  <div style={{ display: 'table-cell', textAlign: 'center', width: '30%' }}>{exp.company}</div>
                  <div style={{ display: 'table-cell', textAlign: 'right', width: '35%' }}>{exp.duration}</div>
                </div>
                <ul style={{ marginTop: '5px', marginBottom: '18px', paddingLeft: '20px' }}>
                  {exp.bullets.map((b, bIdx) => (
                    <li key={bIdx} style={{ marginBottom: '4px' }}>{b.tailored}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>

          {documentPayload.education && documentPayload.education.length > 0 && (
            <>
              <h2 className="pragmatic-h2">Education</h2>
              <div style={{ marginBottom: '15px', textAlign: 'justify' }}>
                <ul style={{ marginTop: '5px', marginBottom: '18px', paddingLeft: '20px' }}>
                  {documentPayload.education.map((edu, i) => (
                    <li key={i} style={{ marginBottom: '4px' }}>
                      <strong>{edu.degree}</strong>, {edu.university}. <span style={{float: 'right', fontWeight: 'bold'}}>{edu.year}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </>
          )}

          {documentPayload.projects && documentPayload.projects.length > 0 && (
            <>
              <h2 className="pragmatic-h2">Projects</h2>
              <div style={{ marginBottom: '15px', textAlign: 'justify' }}>
                <ul style={{ marginTop: '5px', marginBottom: '18px', paddingLeft: '20px' }}>
                  {documentPayload.projects.map((proj, i) => (
                    <li key={i} style={{ marginBottom: '4px' }}>
                      <strong>{proj.name}</strong> - {proj.description}
                    </li>
                  ))}
                </ul>
              </div>
            </>
          )}

          {((documentPayload.certifications && documentPayload.certifications.length > 0) || (documentPayload.awards && documentPayload.awards.length > 0)) && (
            <>
              <h2 className="pragmatic-h2">Certifications & Awards</h2>
              <div style={{ marginBottom: '15px', textAlign: 'justify' }}>
                <ul style={{ marginTop: '5px', marginBottom: '18px', paddingLeft: '20px' }}>
                  {documentPayload.certifications?.map((cert, i) => (
                    <li key={`cert-${i}`} style={{ marginBottom: '4px' }}>
                      <strong>{cert.name}</strong> - {cert.year}
                    </li>
                  ))}
                  {documentPayload.awards?.map((award, i) => (
                    <li key={`award-${i}`} style={{ marginBottom: '4px' }}>
                      <strong>{award.name}</strong> - {award.year}
                    </li>
                  ))}
                </ul>
              </div>
            </>
          )}

          <h2 className="pragmatic-h2">Technologies and Languages</h2>
          <div style={{ marginBottom: '15px', textAlign: 'justify' }}>
            <ul style={{ marginTop: '5px', marginBottom: '18px', paddingLeft: '20px' }}>
              <li><strong>Skills:</strong> {documentPayload.skills.join(', ')}</li>
            </ul>
          </div>

        </div>
      </div>
    </div>
  );
}
