import React, { useContext } from 'react';
import { Link } from 'react-router-dom';
import { AuthContext } from '../contexts/AuthContext';
import { ThemeContext } from '../contexts/ThemeContext';

const Navbar = () => {
  const { user, logout } = useContext(AuthContext);
  const { theme, toggleTheme } = useContext(ThemeContext);

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 gradient-bg shadow-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 bg-white rounded-lg flex items-center justify-center">
              <span className="text-primary-600 font-bold text-lg">C</span>
            </div>
            <Link to="/" className="text-white font-bold text-xl tracking-wide">CodeMentor</Link>
          </div>
          <div className="hidden md:flex items-center space-x-6">
            <Link to="/history" className="text-white hover:text-blue-200">History</Link>
            <Link to="/dashboard" className="text-white hover:text-blue-200">Dashboard</Link>
            <button onClick={toggleTheme} className="text-white hover:text-blue-200">{theme === 'dark' ? 'Light' : 'Dark'} Mode</button>
            {user ? (
              <button onClick={logout} className="text-white hover:text-blue-200">Logout</button>
            ) : (
              <Link to="/login" className="text-white hover:text-blue-200">Login</Link>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;