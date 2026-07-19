import React, { useContext, useEffect, useState } from 'react';
import { Box, Button, Tab, Tabs, TextField, Typography } from '@mui/material';
import { useLocation, useNavigate } from 'react-router-dom';

import { AuthContext } from '../context/AuthContext';
import api from '../services/api';


export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [code, setCode] = useState('');
  const [message, setMessage] = useState('');
  const [activeTab, setActiveTab] = useState(0);
  const [step, setStep] = useState(1);
  const [submitting, setSubmitting] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const { isLoggedIn, login } = useContext(AuthContext);
  const destination = location.state?.from?.pathname || '/dashboard';

  useEffect(() => {
    setStep(1);
    setEmail('');
    setPassword('');
    setCode('');
    setMessage('');
  }, [activeTab]);

  useEffect(() => {
    if (isLoggedIn) navigate(destination, { replace: true });
  }, [destination, isLoggedIn, navigate]);

  const handleSignIn = async () => {
    if (!email || !password) {
      setMessage('Veuillez saisir votre email et mot de passe.');
      return;
    }
    setSubmitting(true);
    try {
      const response = await api.post('auth/login', { email, password });
      login(response.data.token);
      navigate(destination, { replace: true });
    } catch (error) {
      setMessage(error.response?.data?.detail || 'Identifiants incorrects.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleSignUpSubmit = async () => {
    if (!email || !password) {
      setMessage('Veuillez saisir votre email et choisir un mot de passe.');
      return;
    }
    setSubmitting(true);
    try {
      await api.post('auth/request-code', { email });
      setStep(2);
      setMessage('Code de vérification envoyé à votre email.');
    } catch (error) {
      setMessage(error.response?.data?.detail || error.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleVerifyCode = async () => {
    if (!/^\d{6}$/.test(code)) {
      setMessage('Veuillez saisir le code à six chiffres reçu.');
      return;
    }
    setSubmitting(true);
    try {
      const verification = await api.post('auth/verify-code', { email, code });
      const response = await api.post('auth/set-password', {
        email,
        password,
        verificationToken: verification.data.verificationToken,
      });
      login(response.data.token);
      navigate(destination, { replace: true });
    } catch (error) {
      setMessage(error.response?.data?.detail || 'Code invalide ou expiré.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Box sx={{ mt: 8, mx: 'auto', width: 320 }}>
      <Typography variant="h5" gutterBottom>
        {activeTab === 0 ? 'Connexion' : 'Inscription'}
      </Typography>
      <Tabs value={activeTab} onChange={(_, value) => setActiveTab(value)} centered>
        <Tab label="Se connecter" />
        <Tab label="S'inscrire" />
      </Tabs>
      <Box sx={{ mt: 3 }}>
        <TextField
          fullWidth label="Adresse email" margin="normal" value={email}
          onChange={(event) => setEmail(event.target.value)} type="email"
          disabled={activeTab === 1 && step === 2}
        />
        {(activeTab === 0 || step === 1) && (
          <TextField
            fullWidth label={activeTab === 0 ? 'Mot de passe' : 'Choisir un mot de passe'}
            margin="normal" value={password} onChange={(event) => setPassword(event.target.value)}
            type="password" autoComplete={activeTab === 0 ? 'current-password' : 'new-password'}
          />
        )}
        {activeTab === 1 && step === 2 && (
          <TextField
            fullWidth label="Code de vérification" margin="normal" value={code}
            onChange={(event) => setCode(event.target.value)} inputProps={{ inputMode: 'numeric', maxLength: 6 }}
          />
        )}
        <Button
          fullWidth variant="contained" sx={{ mt: 2 }} disabled={submitting}
          onClick={activeTab === 0 ? handleSignIn : step === 1 ? handleSignUpSubmit : handleVerifyCode}
        >
          {activeTab === 0 ? 'Se connecter' : step === 1 ? "Valider l'inscription" : 'Vérifier le code'}
        </Button>
        {message && <Typography role="status" variant="body2" sx={{ mt: 2 }}>{message}</Typography>}
      </Box>
    </Box>
  );
}
