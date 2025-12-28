
$(O)/PhysicalServer.o: PhysicalServer.cc
	@mkdir -p $(dir $@)
	$(CXX) -c $(CXXFLAGS) $(COPTS) -o $@ $<
