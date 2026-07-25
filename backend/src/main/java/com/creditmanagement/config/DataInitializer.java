package com.creditmanagement.config;

import com.creditmanagement.entity.Role;
import com.creditmanagement.entity.User;
import com.creditmanagement.repository.UserRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;

@Component
public class DataInitializer implements CommandLineRunner {
    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;

    @Autowired
    public DataInitializer(UserRepository userRepository, PasswordEncoder passwordEncoder) {
        this.userRepository = userRepository;
        this.passwordEncoder = passwordEncoder;
    }

    @Override
    public void run(String... args) {
        if (userRepository.count() == 0) {
            User admin = new User();
            admin.setUsername("admin");
            admin.setPassword(passwordEncoder.encode("admin123"));
            admin.setFirstName("Admin");
            admin.setLastName("User");
            admin.setRole(Role.ADMIN);
            userRepository.save(admin);

            User advisor = new User();
            advisor.setUsername("advisor");
            advisor.setPassword(passwordEncoder.encode("advisor123"));
            advisor.setFirstName("Advisor");
            advisor.setLastName("User");
            advisor.setRole(Role.ADVISOR);
            userRepository.save(advisor);

            User creditManager = new User();
            creditManager.setUsername("manager");
            creditManager.setPassword(passwordEncoder.encode("manager123"));
            creditManager.setFirstName("Credit");
            creditManager.setLastName("Manager");
            creditManager.setRole(Role.CREDIT_MANAGER);
            userRepository.save(creditManager);
        }
    }
}
