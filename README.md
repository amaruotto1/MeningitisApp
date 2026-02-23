### **Meningitis Diagnosis System: A Resilient Kubernetes-Native ML Infrastructure**

Welcome to the Meningitis Diagnosis System, an advanced cloud-native project that bridges the gap between Machine Learning and high-availability infrastructure. This system is designed to provide rapid, reliable meningitis risk assessments and diagnoses, leveraging Multi-Layer Perceptron (MLP) models served through a highly scalable Kubernetes environment.


#### **Project Vision**

In a medical context, system availability isn't just a requirement—it's a necessity. This project demonstrates how to deploy an ML application capable of handling up to 50,000 users while maintaining low latency and extreme resilience. By using an infrastructure-as-code approach, we ensure that the diagnostic tool remains stable even under massive traffic spikes.


#### **Technical Architecture \& Design Decisions**

The architecture is built on KIND (Kubernetes IN Docker) and follows modern DevOps best practices:

* **Intelligent Scaling**: We utilize the Horizontal Pod Autoscaler (HPA) to dynamically scale the application from 3 to 9 replicas based on CPU utilization. We chose a 60% threshold to ensure we scale before performance begins to degrade.
* **Edge Security**: An NGINX Ingress Controller manages all incoming traffic, providing an essential layer of security through Rate Limiting and WAF-like capabilities to prevent DDoS attacks.
* **Self-Healing Mechanisms**: Reliability is baked in. We implemented a triple-probe system:

&nbsp;	- **Startup Probes**: Give the MLP models (~85MB each) time to load into memory without being killed by the orchestrator.
        - **Readiness Probes**: Ensure traffic only hits pods that are fully initialized.
        - **Liveness Probes**: Automatically restart pods if the Streamlit engine hangs.

* **Network Isolation**: Strict Network Policies ensure that the application pods only communicate with the Ingress Controller, minimizing the internal attack surface.
  

#### **Performance Validation \& "The Sweet Spot"**

A core part of this project was the empirical validation of resource limits. Through rigorous stress testing with wrk and ab, we identified that 9 replicas represent the "Sweet Spot" for this infrastructure—maximizing throughput without causing hardware contention on the host machine.

Our resource allocation was validated against real-time data:

* **CPU (500m Limit)**: Validated by observing pods hitting 498-500m during peak inference, ensuring maximum power without host saturation.
* **Memory (512Mi Limit)**: While the app consumes ~245Mi (RSS) to hold models and libraries, the 512Mi limit provides a 100% safety margin to prevent Out-Of-Memory (OOM) errors during complex data processing.

  

#### **Prerequisites**

* Docker Desktop (with at least 8GB RAM allocated)
* KIND and kubectl installed on your machine.
  

#### **Deployment Steps**

* **Initialize the Cluster**:    kind create cluster --config kind-config.yaml
* **Deploy the Ingress Controller**: Follow the KIND-specific NGINX deployment guide to enable port mapping.
* **Apply Manifests**:      kubectl apply -f k8s/ to deploy the HPA, Service, Deployment, and Network Policies.
* **Access the App**: Visit http://localhost:8080 to start the diagnostic interface.
  

#### **The Stack**

* **Frontend/API**: Streamlit (Python 3.11+)
* **Machine Learning**: Scikit-learn, Joblib (Multi-Layer Perceptron)
* **Orchestration**: Kubernetes (KIND)
* **Security \& Load Balancing**: NGINX Ingress
* **Monitoring**: Kubernetes Metrics Server
