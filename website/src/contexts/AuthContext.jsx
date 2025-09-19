import { createContext, useContext, useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import '../styles/FuturisticBackground.css';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [customer, setCustomer] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  const location = useLocation();

  const checkAuth = async () => {
    try {
      const response = await fetch('/api/auth/me', {
        credentials: 'include',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        const customerData = await response.json();
        setCustomer(customerData);
        if (location.pathname === '/login') {
          navigate('/', { replace: true });
        }
      } else {
        setCustomer(null);
        if (location.pathname !== '/login' && location.pathname !== '/top-podcasts') {
          navigate('/login', { replace: true });
        }
      }
    } catch (error) {
      console.error('Auth check failed:', error);
      setCustomer(null);
      if (location.pathname !== '/login' && location.pathname !== '/top-podcasts') {
        navigate('/login', { replace: true });
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    checkAuth();
  }, []);

  const login = async (email, password) => {
    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json'
        },
        credentials: 'include',
        body: JSON.stringify({ email, password }),
      });

      if (!response.ok) {
        const error = await response.json();
        // Handle specific authentication errors
        if (response.status === 401 && error.detail === 'Invalid credentials') {
          throw new Error('Invalid email or password. Please check your credentials and try again.');
        }
        throw new Error(error.detail || 'Login failed');
      }

      const customerData = await response.json();
      setCustomer(customerData);
      navigate('/', { replace: true });
      return true;
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  };

  const logout = async () => {
    try {
      // Close any active WebSocket connections
      if (window.activeWebSocket) {
        window.activeWebSocket.close();
        window.activeWebSocket = null;
      }

      await fetch('/api/auth/logout', {
        method: 'POST',
        credentials: 'include',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json'
        }
      });
      setCustomer(null);
      navigate('/login', { replace: true });
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const updateCustomerCredits = async (newBalance) => {
    try {
      const response = await fetch('/api/auth/update-credits', {
        method: 'POST',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json'
        },
        credentials: 'include',
        body: JSON.stringify({ credit_balance: newBalance }),
      });

      if (!response.ok) {
        throw new Error('Failed to update credits');
      }

      const updatedCustomer = await response.json();
      setCustomer(updatedCustomer);
    } catch (error) {
      console.error('Credit update error:', error);
      throw error;
    }
  };

  if (loading) {
    return (
      <div className="futuristic-background" style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div className="loading-text">Loading...</div>
      </div>
    );
  }

  return (
    <AuthContext.Provider value={{ customer, login, logout, updateCustomerCredits }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};